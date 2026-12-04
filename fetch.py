#!/usr/bin/env python3
"""Fetch live VM config from Proxmox, read-only, and write exports.

Version 3.12, 2026-12-04. Ashwathama only in this repo.
Usage, on the laptop, token in an env var only:
  export PVE_TOKEN_ASHWATHAMA='vishal@pam!vishal_read_only=<secret>'
  python3 fetch.py --site ashwathama --tfvars-v1plus vms-v1plus.auto.tfvars
  cp vms-v1plus.auto.tfvars terraform/ashwathama/vms.auto.tfvars
  cd terraform/ashwathama && terraform fmt && terraform validate && terraform plan
--site also accepts hercules or hanuman, with --node, for later.
Read-only: only GET, no POST, PUT or DELETE. No secrets in output.
"""
import argparse
import csv
import json
import os
import re
import sys
import tempfile

import requests
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

DISK_KEYS = re.compile(r"^(scsi|sata|virtio|ide)\d+$")
NIC_KEYS = re.compile(r"^net\d+$")
SIZE_RE = re.compile(r"^(\d+(?:\.\d+)?)([KMGT])$")
UNIT_BYTES = {"K": 1024, "M": 1024 ** 2, "G": 1024 ** 3, "T": 1024 ** 4}

# Primary disk, confirmed 2026-12-03: VM 100 main disk is 30 GB,
# other disk 700 GB holds backups. VMs 118, 146, 160: OS on scsi0.
# Only the interface is fixed here, size and format come from live.
PRIMARY_DISK = {"100": "scsi0", "118": "scsi0", "146": "scsi0", "160": "scsi0"}

# VM 100 only: provider import leaves its memory block empty in state,
# so the module omits the block and live RAM 512 stays untouched.
MEMORY_IGNORE_VM_IDS = {100}

# RAM override removed 2026-12-04: VMs 139 and 168 were restarted,
# live RAM now matches tfvars (139 is 2048, 168 is 4096). Keep empty.
RAM_OVERRIDE = {}



# Three separate Proxmox clusters, not dev/staging/prod. Hercules and
# Hanuman node names are not known yet, so --site needs --node there.
SITES = {
    "ashwathama": {"host": "ashwathama.opstree.net", "node": "op-srv-01",
                   "ip": "192.168.10.211", "token_env": "PVE_TOKEN_ASHWATHAMA"},
    "hercules": {"host": "192.168.10.212", "node": None,
                 "ip": "192.168.10.212", "token_env": "PVE_TOKEN_HERCULES"},
    "hanuman": {"host": "192.168.10.213", "node": None,
                "ip": "192.168.10.213", "token_env": "PVE_TOKEN_HANUMAN"},
}

def resolve_primary_disk(data_disks, vmid):
    """Return (primary_disk, is_override) for a VM's data disks.

    One data disk: that disk, not an override.
    Several data disks and VM ID in PRIMARY_DISK: the disk on the
    named interface, an override. Several data disks and no entry
    in PRIMARY_DISK: None, the VM stays ambiguous and excluded.
    """
    if not data_disks:
        return None, False
    if len(data_disks) == 1:
        return data_disks[0], False
    interface = PRIMARY_DISK.get(str(vmid))
    if not interface:
        return None, False
    for disk in data_disks:
        if disk["interface"] == interface:
            return disk, True
    return None, False


def redact(text, token):
    if not text:
        return text
    if token:
        return text.replace(token, "[REDACTED]")
    return text


def hcl_str(value):
    """Return a HCL-escaped string literal. json.dumps is valid HCL here."""
    return json.dumps(value, ensure_ascii=False)


def parse_size_gb(size_raw):
    """Parse a Proxmox size like 1.5G, 1T, 512M, 200G to float GB.

    Returns None when the value is absent or unparsable, never 0 for a
    value that was present but could not be understood.
    """
    if size_raw is None:
        return None
    text = str(size_raw).strip()
    if not text:
        return None
    m = SIZE_RE.match(text)
    if not m:
        return None
    number = float(m.group(1))
    unit = m.group(2)
    return number * UNIT_BYTES[unit] / float(1024 ** 3)


def parse_options(raw):
    """Split a Proxmox config value into first token and key=value options."""
    if raw is None:
        return "", {}
    text = str(raw)
    parts = [p for p in text.split(",") if p != ""]
    if not parts:
        return "", {}
    first = parts[0]
    options = {}
    for part in parts[1:]:
        if "=" in part:
            key, value = part.split("=", 1)
            options[key.strip()] = value.strip()
        else:
            options[part.strip()] = ""
    return first, options


def parse_bool_option(options, key):
    value = options.get(key)
    if value is None or value == "":
        return None
    if value in ("1", "true", "True", "yes", "on"):
        return True
    if value in ("0", "false", "False", "no", "off"):
        return False
    return None


def classify_disk(key, raw):
    text = str(raw or "")
    if key == "efidisk0":
        return "efi-disk"
    if key == "tpmstate0":
        return "tpm-state"
    if "cloudinit" in text:
        return "cloud-init"
    if "media=cdrom" in text or text.startswith("none") or text == "cdrom":
        return "cdrom"
    return "data"


def parse_disk_device(key, raw):
    first, options = parse_options(raw)
    kind = classify_disk(key, raw)
    datastore = ""
    volume = first
    if ":" in first:
        datastore, volume = first.split(":", 1)
    size_gb = parse_size_gb(options.get("size"))
    file_format = options.get("format")
    if not file_format and "." in volume:
        suffix = volume.rsplit(".", 1)[-1].lower()
        if suffix in ("qcow2", "raw", "vmdk"):
            file_format = suffix
    return {
        "interface": key,
        "kind": kind,
        "raw": str(raw or ""),
        "file_id": first if kind in ("cdrom", "cloud-init") else None,
        "datastore": datastore if datastore else None,
        "volume": volume if volume else None,
        "size_gb": size_gb,
        "size_raw": options.get("size"),
        "file_format": file_format,
        "iothread": parse_bool_option(options, "iothread"),
        "discard": options.get("discard"),
        "cache": options.get("cache"),
        "ssd": parse_bool_option(options, "ssd"),
        "backup": parse_bool_option(options, "backup"),
        "replicate": parse_bool_option(options, "replicate"),
        "serial": options.get("serial"),
    }


def parse_nic_device(key, raw):
    first, options = parse_options(raw)
    model = ""
    mac = None
    if "=" in first:
        model, mac = first.split("=", 1)
        model = model.strip()
        mac = mac.strip() or None
    else:
        model = first.strip()
    return {
        "interface": key,
        "raw": str(raw or ""),
        "model": model if model else None,
        "mac_address": mac,
        "bridge": options.get("bridge"),
        "firewall": parse_bool_option(options, "firewall"),
        "vlan": options.get("tag"),
        "mtu": options.get("mtu"),
        "queues": options.get("queues"),
        "rate": options.get("rate"),
    }


def parse_agent(raw):
    # Agent key forms: "1", "0", "enabled=1", "enabled=0". Missing means null,
    # never forced true, or the plan adds an agent block that is not live.
    if raw is None or raw == "":
        return None
    text = str(raw).strip()
    if text in ("1", "true", "True"):
        return True
    if text in ("0", "false", "False"):
        return False
    for token in text.split(","):
        token = token.strip()
        if token in ("1", "enabled=1", "enabled=true", "enabled=True"):
            return True
        if token in ("0", "enabled=0", "enabled=false", "enabled=False"):
            return False
    _, options = parse_options(text)
    return parse_bool_option(options, "enabled")


def parse_boot_order(raw):
    if raw is None or raw == "":
        return None
    text = str(raw).strip()
    if text.startswith("order="):
        order = text[len("order="):]
        return [d.strip() for d in order.split(";") if d.strip()] or None
    return None


def parse_int_or_none(value):
    if value is None or value == "":
        return None
    try:
        return int(value)
    except (TypeError, ValueError):
        return None


def parse_template(config, listing):
    for source in (config, listing):
        if not source:
            continue
        value = source.get("template")
        if value in (1, "1", True, "true"):
            return True
        if value in (0, "0", False, "false"):
            return False
    return None


def parse_onboot(value):
    # Missing onboot means False. None would let the provider default to true
    # and propose false -> true for every VM with no onboot key.
    if value in (1, "1", True, "true"):
        return True
    return False


def parse_numa(value):
    # Same missing-key rule as onboot. Missing numa means False,
    # which matches both live and the provider default.
    if value in (1, "1", True, "true"):
        return True
    return False


def parse_bios(value):
    # BIOS from /config, e.g. seabios or ovmf. Missing means null,
    # never a guessed seabios, or VM 118 live ovmf becomes seabios.
    if value is None:
        return None
    text = str(value).strip()
    return text if text else None


def parse_hotplugged(cfg):
    # hotplugged maps to /config vcpus. Missing means 0, the provider default.
    # The raw vcpus value is also in the CSV, for checking the next plan.
    value = parse_int_or_none(cfg.get("vcpus")) if cfg else None
    return value if value is not None else 0


def parse_ciupgrade(value):
    # ciupgrade from /config: 0 is false, 1 is true, missing means null.
    # Only a VM with ciupgrade set, e.g. VM 149 with 0, gets a block.
    if value in (1, "1", True, "true"):
        return True
    if value in (0, "0", False, "false"):
        return False
    return None


def parse_started(status, listing):
    # Missing status is unknown, not stopped. Unknown stays None, the module
    # omits started, and the plan shows it instead of starting a stopped VM.
    value = None
    if status:
        value = status.get("status")
    if not value and listing:
        value = listing.get("status")
    if value == "running":
        return True
    if value == "stopped":
        return False
    return None


def write_csv_atomic(path, fieldnames, rows):
    directory = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".fetch-tmp-", suffix=".csv")
    try:
        with os.fdopen(fd, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(rows)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def write_text_atomic(path, text):
    directory = os.path.dirname(path) or "."
    fd, tmp = tempfile.mkstemp(dir=directory, prefix=".fetch-tmp-", suffix=".txt")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as f:
            f.write(text)
        os.replace(tmp, path)
    except BaseException:
        try:
            os.unlink(tmp)
        except OSError:
            pass
        raise


def hcl_value(value):
    if value is None:
        return "null"
    if isinstance(value, bool):
        return "true" if value else "false"
    if isinstance(value, (int, float)):
        return repr(value)
    if isinstance(value, list):
        return "[" + ", ".join(hcl_value(v) for v in value) + "]"
    return hcl_str(str(value))


def hcl_disk_lines(disks, indent="    "):
    """One data disk per block, one field per line. Run terraform fmt to align."""
    data = [d for d in disks if d["kind"] == "data"]
    if not data:
        return [indent + "disks = []"]
    lines = [indent + "disks = ["]
    for i, d in enumerate(data):
        dsize = d["size_gb"]
        if dsize is not None and float(dsize).is_integer():
            dsize = int(dsize)
        fields = [
            ("interface", hcl_str(d["interface"])),
            ("datastore_id", hcl_value(d["datastore"])),
            ("size_gb", hcl_value(dsize)),
            ("file_format", hcl_value(d["file_format"])),
            ("iothread", hcl_value(d["iothread"])),
            ("backup", hcl_value(d.get("backup"))),
            ("replicate", hcl_value(d.get("replicate"))),
        ]
        lines.append(indent + "  {")
        for key, val in fields:
            lines.append(indent + "    " + key + " = " + val)
        lines.append(indent + "  }" + ("," if i < len(data) - 1 else ""))
    lines.append(indent + "]")
    return lines


def hcl_nic_lines(nics, indent="    "):
    """One NIC per block, one field per line, same readable format."""
    if not nics:
        return [indent + "network_devices = []"]
    lines = [indent + "network_devices = ["]
    for i, n in enumerate(nics):
        fields = [
            ("interface", hcl_str(n["interface"])),
            ("bridge", hcl_value(n["bridge"])),
            ("model", hcl_value(n["model"])),
            ("mac_address", hcl_value(n["mac_address"])),
            ("firewall", hcl_value(n["firewall"])),
        ]
        lines.append(indent + "  {")
        for key, val in fields:
            lines.append(indent + "    " + key + " = " + val)
        lines.append(indent + "  }" + ("," if i < len(nics) - 1 else ""))
    lines.append(indent + "]")
    return lines


def hcl_tags_lines(tags, indent="    "):
    """One tag per line. Empty tags stay on one line, tags = []."""
    if not tags:
        return [indent + "tags = []"]
    lines = [indent + "tags = ["]
    for i, tag in enumerate(tags):
        lines.append(indent + "  " + hcl_str(tag) + ("," if i < len(tags) - 1 else ""))
    lines.append(indent + "]")
    return lines



def hcl_vm_entry(vm):
    lines = []
    lines.append("    name = " + hcl_str(vm["name"]))
    lines.append("    node = " + hcl_str(vm["node"]))
    lines.append("    description = " + hcl_value(vm.get("description")))
    lines.append("    hotplug = " + hcl_value(vm.get("hotplug")))
    lines.append("    cpu = " + hcl_value(vm["cpu"]))
    lines.append("    cpu_affinity = " + hcl_value(vm.get("cpu_affinity")))
    lines.append("    initialization_upgrade = " + hcl_value(vm.get("initialization_upgrade")))
    lines.append("    cpu_type = " + hcl_value(vm.get("cpu_type")))
    lines.append("    scsi_hardware = " + hcl_value(vm.get("scsi_hardware")))
    lines.append("    on_boot = " + hcl_value(vm.get("on_boot")))
    lines.append("    started = " + hcl_value(vm.get("started")))
    lines.append("    cdrom_file_id = " + hcl_value(vm.get("cdrom_file_id")))
    lines.append("    cdrom_interface = " + hcl_value(vm.get("cdrom_interface")))
    lines.append("    sockets = " + hcl_value(vm["sockets"]))
    lines.append("    cpu_numa = " + hcl_value(vm.get("cpu_numa")))
    lines.append("    cpu_hotplugged = " + hcl_value(vm.get("cpu_hotplugged")))
    lines.append("    nic_queues = " + hcl_value(vm.get("nic_queues")))
    lines.append("    memory_mb = " + hcl_value(vm["memory_mb"]))
    lines.append("    memory_ignore = " + hcl_value(vm.get("memory_ignore", False)))
    lines.append("    template = " + hcl_value(vm["template"]))
    lines.extend(hcl_disk_lines(vm["disks"]))
    lines.extend(hcl_nic_lines(vm["nics"]))
    lines.append("    ostype = " + hcl_value(vm["ostype"]))
    lines.append("    machine = " + hcl_value(vm["machine"]))
    lines.append("    bios = " + hcl_value(vm["bios"]))
    lines.append("    boot_order = " + hcl_value(vm["boot_order"]))
    lines.append("    agent_enabled = " + hcl_value(vm["agent_enabled"]))
    lines.extend(hcl_tags_lines(vm["tags"]))
    return lines


def hcl_v1plus_entry(vm):
    """One entry for the v1plus tfvars file, vms and templates alike.

    Same field set as the root vms and templates variables in
    terraform/variables.tf, so the file fits the module. It has
    no template field, no sockets, no network_devices and no
    boot_order: the module call forces template true for the
    templates map, and the other three are not in the root
    variable type. The v2 default tfvars (hcl_vm_entry) carries
    those extra fields and is not the file terraform/ uses.
    """
    lines = []
    lines.append("    name = " + hcl_str(vm["name"]))
    lines.append("    node = " + hcl_str(vm["node"]))
    lines.append("    description = " + hcl_value(vm.get("description")))
    lines.append("    hotplug = " + hcl_value(vm.get("hotplug")))
    lines.append("    cpu = " + hcl_value(vm["cpu"]))
    lines.append("    cpu_affinity = " + hcl_value(vm.get("cpu_affinity")))
    lines.append("    initialization_upgrade = " + hcl_value(vm.get("initialization_upgrade")))
    lines.append("    cpu_type = " + hcl_value(vm.get("cpu_type")))
    lines.append("    scsi_hardware = " + hcl_value(vm.get("scsi_hardware")))
    lines.append("    on_boot = " + hcl_value(vm.get("on_boot")))
    lines.append("    started = " + hcl_value(vm.get("started")))
    lines.append("    cpu_numa = " + hcl_value(vm.get("cpu_numa")))
    lines.append("    cpu_hotplugged = " + hcl_value(vm.get("cpu_hotplugged")))
    lines.append("    nic_queues = " + hcl_value(vm.get("nic_queues")))
    lines.append("    memory_mb = " + hcl_value(vm["memory_mb"]))
    lines.append("    memory_ignore = " + hcl_value(vm.get("memory_ignore", False)))
    lines.extend(hcl_disk_lines(vm["disks"]))
    lines.append("    bios = " + hcl_value(vm.get("bios")))
    lines.append("    agent_enabled = " + hcl_value(vm.get("agent_enabled")))
    nic = vm["nics"][0] if vm["nics"] else None
    lines.append("    bridge = " + hcl_value(nic["bridge"] if nic else None))
    lines.append("    firewall = " + hcl_value(nic["firewall"] if nic else None))
    lines.append("    cdrom_file_id = " + hcl_value(vm.get("cdrom_file_id")))
    lines.append("    cdrom_interface = " + hcl_value(vm.get("cdrom_interface")))
    lines.append("    ostype = " + hcl_value(vm["ostype"]))
    lines.append("    machine = " + hcl_value(vm["machine"]))
    lines.extend(hcl_tags_lines(vm["tags"]))
    return lines


def main(argv=None):
    parser = argparse.ArgumentParser(description="Fetch Proxmox VM config, read-only.")
    parser.add_argument("--site", default=None, choices=sorted(SITES),
                        help="Site to fetch: ashwathama (default), hercules, hanuman. Sets host, node, token env var and output paths. Hercules and Hanuman need --node, their node names are not known yet and are never guessed.")
    parser.add_argument("--host", default=None,
                        help="Proxmox host, overrides the site default. Ashwathama default ashwathama.opstree.net, Hercules 192.168.10.212, Hanuman 192.168.10.213.")
    parser.add_argument("--node", default=None,
                        help="Proxmox node, overrides the site default. Ashwathama default op-srv-01. Required for hercules and hanuman until their nodes are discovered.")
    parser.add_argument("--out", default=None,
                        help="Config CSV path. Default out/<site>_vms_config.csv.")
    parser.add_argument("--disks-out", default=None,
                        help="Disks CSV path. Default out/<site>_vms_disks.csv.")
    parser.add_argument("--nics-out", default=None,
                        help="NICs CSV path. Default out/<site>_vms_nics.csv.")
    parser.add_argument("--tfvars", default=None,
                        help="v2 tfvars path. Default vms.auto.tfvars for ashwathama, <site>.auto.tfvars for the other sites.")
    parser.add_argument("--tfvars-v1", default=None,
                        help="Also write a v1 schema tfvars file for the terraform/ pack, e.g. vms-v1.auto.tfvars. Uses first data disk and first NIC only.")
    parser.add_argument("--tfvars-v1plus", default=None,
                        help="Also write a v1-plus schema tfvars file, e.g. vms-v1plus.auto.tfvars. v1 fields plus per-VM cpu_type, scsi_hardware, on_boot, started, cpu_numa, cpu_hotplugged, nic_queues, firewall, cdrom_file_id, cdrom_interface, cpu_affinity, description, hotplug, initialization_upgrade, bios, memory_ignore, and a disks list with every data disk (interface, datastore_id, size_gb, file_format, iothread, backup, replicate), plus agent_enabled. v13 schema: same two maps as v12, on_boot and started for templates now come from the live fetch, see v13. v12 schema: the file now carries two maps, vms = {...} and templates = {...}, with the same field set. v11 schema: memory_ignore is added, true only for VM 100. v10 schema: the single disk_gb, datastore_id, file_format, replicate and iothread fields are replaced by the disks list. This is the file the terraform/ pack uses.")
    parser.add_argument("--inventory-out", default=None,
                        help="Reconciliation inventory: one row per listed VM, with VM ID, name, status and template flag. Default out/<site>_vms_inventory.csv.")
    parser.add_argument("--summary-out", default=None,
                        help="Summary JSON path. Default out/<site>_fetch_summary.json.")
    parser.add_argument("--token-env", default=None,
                        help="Env var holding the API token. Default per site, see SITES: PVE_TOKEN_ASHWATHAMA, PVE_TOKEN_HERCULES, PVE_TOKEN_HANUMAN.")
    parser.add_argument("--tls-verify", action="store_true",
                        help="Verify the TLS certificate. Default is OFF, see the warning printed at start.")
    args = parser.parse_args(argv)

    # No --site means ashwathama. Hercules and Hanuman have no node in SITES,
    # so they need --node, the node is never guessed.
    site = args.site or "ashwathama"
    site_cfg = SITES[site]
    if args.node is None and site_cfg["node"] is None:
        print(f"Site {site} ({site_cfg['ip']}) node is unknown, it has not been discovered yet. Pass --node <node name>, e.g. python3 fetch.py --site {site} --node <node name>", file=sys.stderr)
        return 2
    args.site = site
    args.host = args.host or site_cfg["host"]
    args.node = args.node or site_cfg["node"]
    args.token_env = args.token_env or site_cfg["token_env"]
    args.out = args.out or f"out/{site}_vms_config.csv"
    args.disks_out = args.disks_out or f"out/{site}_vms_disks.csv"
    args.nics_out = args.nics_out or f"out/{site}_vms_nics.csv"
    args.tfvars = args.tfvars or ("vms.auto.tfvars" if site == "ashwathama" else f"{site}.auto.tfvars")
    args.inventory_out = args.inventory_out or f"out/{site}_vms_inventory.csv"
    args.summary_out = args.summary_out or f"out/{site}_fetch_summary.json"

    token = os.environ.get(args.token_env, "")
    if not token:
        print(f"Set {args.token_env} first, e.g. export {args.token_env}='vishal@pam!token=secret'", file=sys.stderr)
        return 2

    verify = args.tls_verify
    print("TLS verification: " + ("ON" if verify else "OFF (verify=False). Proxmox uses a self-signed certificate. Suppressing warnings is NOT certificate verification."))
    print("API access: GET only. No VM or host change.")

    session = requests.Session()
    session.headers.update({"Authorization": f"PVEAPIToken={token}"})
    session.verify = verify
    base = f"https://{args.host}:8006/api2/json"

    summary = {
        "site": site,
        "host": args.host,
        "node": args.node,
        "tls_verify": verify,
        "requested": 0,
        "fetched": 0,
        "failed": [],
        "excluded": [],
        "templates": [],
        "templates_in_tfvars": [],
        "ram_overrides": {},
        "primary_disk_overrides": [],
        "warnings": [],
        "partial": False,
        "outputs": {},
    }

    try:
        r = session.get(f"{base}/nodes/{args.node}/qemu", timeout=30)
        r.raise_for_status()
        listings = r.json().get("data", [])
    except Exception as exc:
        print(f"Failed to list VMs on {args.node}: {redact(str(exc), token)}", file=sys.stderr)
        print("No outputs were written. Previous successful outputs were preserved.", file=sys.stderr)
        return 2

    summary["requested"] = len(listings)
    rows = []
    disk_rows = []
    nic_rows = []
    inventory_rows = []
    tfvars_vms = {}
    tfvars_templates = {}

    for listing in sorted(listings, key=lambda x: x.get("vmid", 0)):
        vmid = listing.get("vmid")
        if vmid is None:
            summary["excluded"].append({"vmid": None, "reason": "listing has no vmid"})
            continue
        try:
            cfg_r = session.get(f"{base}/nodes/{args.node}/qemu/{vmid}/config", timeout=30)
            if cfg_r.status_code != 200:
                summary["failed"].append({"vmid": vmid, "step": "config", "status": cfg_r.status_code, "reason": "config fetch failed"})
                continue
            cfg = cfg_r.json().get("data", {})
            status_r = session.get(f"{base}/nodes/{args.node}/qemu/{vmid}/status/current", timeout=30)
            if status_r.status_code != 200:
                summary["failed"].append({"vmid": vmid, "step": "status", "status": status_r.status_code, "reason": "status fetch failed, config was fetched"})
                status = {}
            else:
                status = status_r.json().get("data", {})
        except Exception as exc:
            summary["failed"].append({"vmid": vmid, "step": "fetch", "status": None, "reason": redact(str(exc), token)})
            continue

        template = parse_template(cfg, listing)
        if template:
            summary["templates"].append(vmid)
        name = str(cfg.get("name", listing.get("name", "")) or "")
        if not name:
            summary["excluded"].append({"vmid": vmid, "reason": "no name in config or listing"})
            continue

        disks = []
        for key in sorted(cfg):
            if DISK_KEYS.match(key) or key in ("efidisk0", "tpmstate0"):
                device = parse_disk_device(key, cfg[key])
                disks.append(device)
                disk_rows.append({
                    "VM ID": vmid, "VM Name": name, "Node": args.node,
                    "Interface": device["interface"], "Kind": device["kind"],
                    "Raw": device["raw"], "Datastore": device["datastore"] or "",
                    "Volume": device["volume"] or "", "Size GB": device["size_gb"] if device["size_gb"] is not None else "",
                    "Size Raw": device["size_raw"] or "", "File Format": device["file_format"] or "",
                    "Iothread": device["iothread"] if device["iothread"] is not None else "",
                    "Backup": device["backup"] if device["backup"] is not None else "",
                    "Discard": device["discard"] or "", "Cache": device["cache"] or "",
                })
        nics = []
        for key in sorted(cfg):
            if NIC_KEYS.match(key):
                device = parse_nic_device(key, cfg[key])
                nics.append(device)
                nic_rows.append({
                    "VM ID": vmid, "VM Name": name, "Node": args.node,
                    "Interface": device["interface"], "Raw": device["raw"],
                    "Model": device["model"] or "", "MAC": device["mac_address"] or "",
                    "Bridge": device["bridge"] or "",
                    "Firewall": device["firewall"] if device["firewall"] is not None else "",
                    "VLAN": device["vlan"] or "",
                })

        data_disks = [d for d in disks if d["kind"] == "data"]
        ambiguous = len(data_disks) > 1
        primary_disk, primary_override = resolve_primary_disk(data_disks, vmid)
        if primary_override:
            summary["primary_disk_overrides"].append(vmid)
            summary["warnings"].append(
                f"multi-disk VM {vmid} included with primary {primary_disk['interface']}, "
                "all data disks are in the tfvars disks list, check the plan shows no disk removal before apply"
            )
        # All data disks are managed. v8 kept only scsi0, so its plan
        # wanted to delete the second disks of VMs 100, 118, 146, 160.
        tfvars_disks = data_disks
        cpu = parse_int_or_none(cfg.get("cores", listing.get("cpus")))
        sockets = parse_int_or_none(cfg.get("sockets"))
        live_mem_mb = parse_int_or_none(cfg.get("memory"))
        # RAM_OVERRIDE is empty now, kept for audit. See RAM_OVERRIDE.
        ram_override = vmid in RAM_OVERRIDE
        if ram_override:
            mem_mb = RAM_OVERRIDE[vmid]
            summary["ram_overrides"][vmid] = {"live": live_mem_mb, "tfvars": mem_mb}
        else:
            mem_mb = live_mem_mb
        memory_ignore = vmid in MEMORY_IGNORE_VM_IDS
        ostype = str(cfg.get("ostype", "") or "") or None
        machine = str(cfg.get("machine", "") or "") or None
        bios = parse_bios(cfg.get("bios"))
        boot_order = parse_boot_order(cfg.get("boot"))
        agent_enabled = parse_agent(cfg.get("agent"))
        tags = [t for t in re.split(r"[;,]", str(listing.get("tags", "") or "")) if t.strip()]
        cpu_type = str(cfg.get("cpu", "") or "").strip() or None
        scsi_hardware = str(cfg.get("scsihw", "") or "").strip() or None
        description = str(cfg.get("description", "") or "").strip() or None
        hotplug = str(cfg.get("hotplug", "") or "").strip() or None
        cpu_affinity = str(cfg.get("affinity", "") or "").strip() or None
        initialization_upgrade = parse_ciupgrade(cfg.get("ciupgrade"))
        on_boot = parse_onboot(cfg.get("onboot"))
        cpu_numa = parse_numa(cfg.get("numa"))
        cpu_hotplugged = parse_hotplugged(cfg)
        cpu_vcpus_raw = parse_int_or_none(cfg.get("vcpus"))
        started = parse_started(status, listing)
        cdrom_devices = [d for d in disks if d["kind"] == "cdrom"]
        cdrom_device = cdrom_devices[0] if cdrom_devices else None
        cdrom_file_id = cdrom_device["file_id"] if cdrom_device else None
        cdrom_interface = cdrom_device["interface"] if cdrom_device else None
        first_data_disk = primary_disk if primary_disk is not None else None
        first_nic = nics[0] if nics else None
        disk_file_format = first_data_disk["file_format"] if first_data_disk else None
        disk_replicate = first_data_disk["replicate"] if first_data_disk else None
        disk_iothread = first_data_disk["iothread"] if first_data_disk else None
        nic_firewall = first_nic["firewall"] if first_nic else None
        nic_queues = parse_int_or_none(first_nic["queues"]) if first_nic else None

        rows.append({
            "VM ID": vmid, "VM Name": name, "Node": args.node,
            "Status": str(status.get("status", listing.get("status", "")) or ""),
            "Template": template if template is not None else "",
            "CPU": cpu if cpu is not None else "",
            "Sockets": sockets if sockets is not None else "",
            "RAM MB": mem_mb if mem_mb is not None else "",
            "RAM GB": round(mem_mb / 1024, 2) if mem_mb is not None else "",
            "RAM MB Live": live_mem_mb if live_mem_mb is not None else "",
            "RAM Override": ram_override,
            "Memory Ignore": memory_ignore,
            "Data Disks": len(data_disks),
            "Primary Disk Ambiguous": ambiguous,
            "Primary Disk": primary_disk["interface"] if primary_disk else "",
            "Primary Disk Override": primary_override,
            "Disk Interfaces": ";".join(d["interface"] for d in disks),
            "Disks": ";".join(
                f"{d['interface']}:{int(d['size_gb']) if float(d['size_gb']).is_integer() else d['size_gb']}G"
                if d["size_gb"] is not None else d["interface"]
                for d in data_disks
            ),
            "Disk Kinds": ";".join(d["kind"] for d in disks),
            "NIC Interfaces": ";".join(n["interface"] for n in nics),
            "OS Type": ostype or "",
            "Machine": machine or "",
            "BIOS": bios or "",
            "Boot Order": ";".join(boot_order) if boot_order else "",
            "Boot Raw": str(cfg.get("boot", "") or ""),
            "Agent Enabled": agent_enabled if agent_enabled is not None else "",
            "Agent Raw": str(cfg.get("agent", "") or ""),
            "Tags": str(listing.get("tags", "") or ""),
            "Description": str(cfg.get("description", "") or ""),
            "CPU Type": cpu_type or "",
            "SCSI Hardware": scsi_hardware or "",
            "On Boot": on_boot if on_boot is not None else "",
            "Started": started if started is not None else "",
            "CDROM Interface": cdrom_interface or "",
            "CDROM File ID": cdrom_file_id or "",
            "Disk File Format": disk_file_format or "",
            "Disk Replicate": disk_replicate if disk_replicate is not None else "",
            "Disk Iothread": disk_iothread if disk_iothread is not None else "",
            "NIC Firewall": nic_firewall if nic_firewall is not None else "",
            "CPU NUMA": cpu_numa,
            "CPU Hotplugged": cpu_hotplugged,
            "CPU VCPUs Raw": cpu_vcpus_raw if cpu_vcpus_raw is not None else "",
            "NIC Queues": nic_queues if nic_queues is not None else "",
            "CPU Affinity": cpu_affinity or "",
            "Hotplug": hotplug or "",
            "Initialization Upgrade": initialization_upgrade if initialization_upgrade is not None else "",
        })
        inventory_rows.append({
            "VM ID": vmid, "VM Name": name, "Node": args.node,
            "Status": str(status.get("status", listing.get("status", "")) or ""),
            "Template": template if template is not None else "",
            "CPU": cpu if cpu is not None else "",
            "Sockets": sockets if sockets is not None else "",
            "RAM MB": mem_mb if mem_mb is not None else "",
            "RAM MB Live": live_mem_mb if live_mem_mb is not None else "",
            "RAM Override": ram_override,
            "Data Disks": len(data_disks),
            "NICs": len(nics),
            "CPU Type": cpu_type or "",
            "On Boot": on_boot,
            "Started": started if started is not None else "",
            "CDROM File ID": cdrom_file_id or "",
            "CPU NUMA": cpu_numa,
            "CPU Hotplugged": cpu_hotplugged,
            "NIC Queues": nic_queues if nic_queues is not None else "",
            "CPU Affinity": cpu_affinity or "",
            "Hotplug": hotplug or "",
            "Initialization Upgrade": initialization_upgrade if initialization_upgrade is not None else "",
        })
        summary["fetched"] += 1

        # Templates go in the templates map, never the vms map, or Terraform
        # would try to start them. Live on_boot and started are used as-is.
        if ambiguous and not primary_override:
            summary["excluded"].append({"vmid": vmid, "reason": "multiple data disks, primary disk ambiguous, see disks CSV, not silently chosen"})
            continue
        if primary_override and not primary_disk:
            summary["excluded"].append({"vmid": vmid, "reason": "primary disk override interface not found in live config, see disks CSV"})
            continue
        if not data_disks:
            summary["excluded"].append({"vmid": vmid, "reason": "no data disk found, see disks CSV"})
            continue

        entry = {
            "name": name, "node": args.node, "cpu": cpu, "sockets": sockets,
            "memory_mb": mem_mb, "memory_ignore": memory_ignore,
            "template": bool(template), "disks": tfvars_disks,
            "nics": nics, "ostype": ostype, "machine": machine, "bios": bios,
            "boot_order": boot_order, "agent_enabled": agent_enabled, "tags": tags,
            "cpu_type": cpu_type, "scsi_hardware": scsi_hardware,
            "on_boot": on_boot, "started": started,
            "cpu_numa": cpu_numa, "cpu_hotplugged": cpu_hotplugged,
            "nic_queues": nic_queues,
            "cdrom_file_id": cdrom_file_id, "cdrom_interface": cdrom_interface,
            "description": description, "hotplug": hotplug,
            "cpu_affinity": cpu_affinity,
            "initialization_upgrade": initialization_upgrade,
        }
        if template:
            tfvars_templates[str(vmid)] = entry
            summary["templates_in_tfvars"].append(vmid)
        else:
            tfvars_vms[str(vmid)] = entry

    summary["partial"] = bool(summary["failed"]) or summary["fetched"] < summary["requested"]
    summary["outputs"] = {"csv": args.out, "disks_csv": args.disks_out, "nics_csv": args.nics_out, "tfvars": args.tfvars, "tfvars_v1": args.tfvars_v1, "tfvars_v1plus": args.tfvars_v1plus, "inventory_csv": args.inventory_out, "summary": args.summary_out}

    # Write outputs atomically. On a partial or failed run, write PARTIAL
    # files and preserve previous successful outputs.
    suffix = ".PARTIAL" if summary["partial"] else ""
    out_csv = args.out + suffix if suffix else args.out
    out_disks = args.disks_out + suffix if suffix else args.disks_out
    out_nics = args.nics_out + suffix if suffix else args.nics_out
    out_tfvars = args.tfvars + suffix if suffix else args.tfvars
    out_inventory = args.inventory_out + suffix if suffix else args.inventory_out
    out_summary = args.summary_out + suffix if suffix else args.summary_out
    out_tfvars_v1 = None
    if args.tfvars_v1:
        out_tfvars_v1 = args.tfvars_v1 + suffix if suffix else args.tfvars_v1
    out_tfvars_v1plus = None
    if args.tfvars_v1plus:
        out_tfvars_v1plus = args.tfvars_v1plus + suffix if suffix else args.tfvars_v1plus

    write_paths = [out_csv, out_disks, out_nics, out_tfvars, out_inventory, out_summary]
    if out_tfvars_v1:
        write_paths.append(out_tfvars_v1)
    if out_tfvars_v1plus:
        write_paths.append(out_tfvars_v1plus)
    for path in write_paths:
        directory = os.path.dirname(path)
        if directory:
            os.makedirs(directory, exist_ok=True)

    vm_fields = list(rows[0].keys()) if rows else ["VM ID", "VM Name", "Node", "Status"]
    disk_fields = list(disk_rows[0].keys()) if disk_rows else ["VM ID", "VM Name", "Interface", "Kind"]
    nic_fields = list(nic_rows[0].keys()) if nic_rows else ["VM ID", "VM Name", "Interface", "Model"]
    inventory_fields = list(inventory_rows[0].keys()) if inventory_rows else ["VM ID", "VM Name", "Node", "Status", "Template"]

    write_csv_atomic(out_csv, vm_fields, rows)
    write_csv_atomic(out_disks, disk_fields, disk_rows)
    write_csv_atomic(out_nics, nic_fields, nic_rows)
    write_csv_atomic(out_inventory, inventory_fields, inventory_rows)

    tfvars_lines = ["vms = {"]
    for vm_id in sorted(tfvars_vms, key=int):
        vm = tfvars_vms[vm_id]
        tfvars_lines.append(f'  {hcl_str(vm_id)} = {{')
        for line in hcl_vm_entry(vm):
            tfvars_lines.append(line)
        tfvars_lines.append("  }")
    tfvars_lines.append("}")
    # Templates are a separate map, never merged into vms.
    tfvars_lines.append("")
    tfvars_lines.append("templates = {")
    for vm_id in sorted(tfvars_templates, key=int):
        vm = tfvars_templates[vm_id]
        tfvars_lines.append(f'  {hcl_str(vm_id)} = {{')
        for line in hcl_vm_entry(vm):
            tfvars_lines.append(line)
        tfvars_lines.append("  }")
    tfvars_lines.append("}")
    write_text_atomic(out_tfvars, "\n".join(tfvars_lines) + "\n")
    if out_tfvars_v1:
        v1_lines = ["vms = {"]
        for vm_id in sorted(tfvars_vms, key=int):
            vm = tfvars_vms[vm_id]
            data_disk = next((d for d in vm["disks"] if d["kind"] == "data"), None)
            nic = vm["nics"][0] if vm["nics"] else None
            if len(vm["disks"]) > 1 or len(vm["nics"]) > 1:
                print(f"Warning VM {vm_id}: v1 tfvars keeps first data disk and first NIC only, extra devices are in the disks and NICs CSVs.", file=sys.stderr)
            size = data_disk["size_gb"] if data_disk else None
            if size is not None and float(size).is_integer():
                size = int(size)
            v1_lines.append(f"  {hcl_str(vm_id)} = {{")
            v1_lines.append("    name = " + hcl_str(vm["name"]))
            v1_lines.append("    node = " + hcl_str(vm["node"]))
            v1_lines.append("    cpu = " + hcl_value(vm["cpu"]))
            v1_lines.append("    memory_mb = " + hcl_value(vm["memory_mb"]))
            v1_lines.append("    disk_gb = " + hcl_value(size))
            v1_lines.append("    datastore_id = " + hcl_value(data_disk["datastore"] if data_disk else None))
            v1_lines.append("    bridge = " + hcl_value(nic["bridge"] if nic else None))
            v1_lines.append("    ostype = " + hcl_value(vm["ostype"]))
            v1_lines.append("    machine = " + hcl_value(vm["machine"]))
            v1_lines.extend(hcl_tags_lines(vm["tags"]))
            v1_lines.append("  }")
        v1_lines.append("}")
        write_text_atomic(out_tfvars_v1, "\n".join(v1_lines) + "\n")
    if out_tfvars_v1plus:
        # One file, two maps: vms, then templates. Copy it to
        # terraform/ashwathama/vms.auto.tfvars, it carries both.
        v1p_lines = ["vms = {"]
        for vm_id in sorted(tfvars_vms, key=int):
            vm = tfvars_vms[vm_id]
            v1p_lines.append(f"  {hcl_str(vm_id)} = {{")
            for line in hcl_v1plus_entry(vm):
                v1p_lines.append(line)
            v1p_lines.append("  }")
        v1p_lines.append("}")
        v1p_lines.append("")
        v1p_lines.append("templates = {")
        for vm_id in sorted(tfvars_templates, key=int):
            vm = tfvars_templates[vm_id]
            v1p_lines.append(f"  {hcl_str(vm_id)} = {{")
            for line in hcl_v1plus_entry(vm):
                v1p_lines.append(line)
            v1p_lines.append("  }")
        v1p_lines.append("}")
        write_text_atomic(out_tfvars_v1plus, "\n".join(v1p_lines) + "\n")
    summary["memory_ignore"] = sorted(int(k) for k, v in tfvars_vms.items() if v.get("memory_ignore"))
    summary["templates_in_tfvars"] = sorted(int(k) for k in tfvars_templates)
    write_text_atomic(out_summary, json.dumps(summary, indent=2) + "\n")

    print(f"Requested: {summary['requested']}, fetched: {summary['fetched']}, failed: {len(summary['failed'])}, excluded: {len(summary['excluded'])}, templates: {len(summary['templates'])}, templates in tfvars: {len(summary['templates_in_tfvars'])}")
    memory_ignore_ids = summary["memory_ignore"]
    if memory_ignore_ids:
        print(f"Memory ignore (provider import gap, memory block omitted in Terraform, live RAM unchanged): {memory_ignore_ids}")
    if summary["ram_overrides"]:
        for vmid in sorted(summary["ram_overrides"]):
            override = summary["ram_overrides"][vmid]
            print(f"RAM override VM {vmid}: live {override['live']} MB, tfvars {override['tfvars']} MB (original white value, pending orange value not applied until restart)")
    if summary["templates_in_tfvars"]:
        print(f"Templates in tfvars: {summary['templates_in_tfvars']}")
    if summary["primary_disk_overrides"]:
        print(f"Primary disk overrides: {summary['primary_disk_overrides']}")
    if summary["warnings"]:
        for warning in summary["warnings"]:
            print(f"Warning: {warning}", file=sys.stderr)
    if summary["failed"]:
        for item in summary["failed"]:
            print(f"Failed VM {item['vmid']}: {item['step']} status={item['status']} reason={item['reason']}", file=sys.stderr)
    if summary["excluded"]:
        for item in summary["excluded"]:
            print(f"Excluded VM {item['vmid']}: {item['reason']}", file=sys.stderr)
    if summary["partial"]:
        print(f"PARTIAL run. Outputs written with .PARTIAL suffix, previous successful outputs preserved: {out_csv}, {out_tfvars}", file=sys.stderr)
        return 1
    print(f"Wrote {len(rows)} VMs to {out_csv}")
    print(f"Wrote {len(inventory_rows)} VMs to {out_inventory}")
    print(f"Wrote {len(tfvars_vms)} VMs and {len(tfvars_templates)} templates to {out_tfvars}")
    if out_tfvars_v1:
        print(f"Wrote {len(tfvars_vms)} VMs to {out_tfvars_v1} (v1 schema, first disk and first NIC only, templates not included)")
    if out_tfvars_v1plus:
        print(f"Wrote {len(tfvars_vms)} VMs and {len(tfvars_templates)} templates to {out_tfvars_v1plus} (v1-plus schema v13, per-VM cpu_type, scsi_hardware, on_boot, started, cpu_numa, cpu_hotplugged, nic_queues, firewall, cdrom_file_id, cdrom_interface, cpu_affinity, description, hotplug, initialization_upgrade, bios, memory_ignore, agent_enabled, and a disks list with every data disk, each with backup; templates are a separate map after the vms map)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
