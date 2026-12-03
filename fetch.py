#!/usr/bin/env python3
"""Fetch live VM config from Proxmox, read-only, and write enriched exports.

Usage, on Vishal's laptop, where the token lives:
  export PVE_TOKEN_ASHWATHAMA='vishal@pam!vishal_read_only=<secret>'
  python3 fetch.py --host ashwathama.opstree.net --node op-srv-01 --out out/ashwathama_vms_config.csv --tfvars vms.auto.tfvars --tfvars-v1 vms-v1.auto.tfvars --inventory-out out/ashwathama_vms_inventory.csv

This is version 3.3, 2026-12-03, based on version 3.2.
New in version 3.3, v5, final 3 VMs from the v4 plan:
- cpu affinity per VM, from Proxmox /config key "affinity",
  e.g. VM 131 live "0,1". Missing means null, omit it.
- description per VM, from Proxmox /config key "description",
  e.g. VM 149 live "Managed by Terraform.". Missing or empty
  means null, omit it.
- hotplug per VM, from Proxmox /config key "hotplug", e.g.
  VM 149 live "network,disk,usb". Missing means null, omit it.
  hotplug is optional and computed in the provider schema, so
  omitting it keeps the live value and shows no diff.
- initialization upgrade per VM, from Proxmox /config key
  "ciupgrade", 0 is false, 1 is true, missing is null. The
  bpg provider maps initialization.upgrade to PVE ciupgrade
  (provider source: Upgrade CustomBool json ciupgrade). Only
  a VM with ciupgrade set in config gets an initialization
  block, e.g. VM 149 live upgrade false.
- cdrom file_id "none" is a real live value, not null. The
  v3 and v4 module omitted the cdrom block when file_id was
  "none", and the v4 plan showed VM 151 live cdrom file_id
  "none" being removed. fetch.py already wrote "none", the
  fix is in the module, see terraform/modules/vm/main.tf.
This is version 3.2, 2026-12-03, based on version 3.1.
New in version 3.2:
- on_boot missing in config means False, not null, because Proxmox
  treats a missing onboot key as 0 and the provider defaults to true.
- Per-VM cpu numa from config "numa", cpu hotplugged from config
  "vcpus", and NIC queues from the net0 "queues" option.
- Per-VM fields, no module defaults: cpu type, scsi hardware, on_boot,
  started, cdrom file_id and interface, disk file_format, replicate
  and iothread, NIC firewall. These come from /config and
  /status/current per VM, and are written to the config CSV, the
  inventory CSV, the v2 tfvars, and a new v1-plus tfvars file.
  The v2 plan showed 18 VMs differing from the v2 module defaults
  (host, qcow2, firewall true, virtio-scsi-single, ubuntu24 cdrom),
  so those defaults were removed. A null value means unknown, never
  a guessed default.
This is version 3, clean rebuild 2026-12-03, based on version 2 (M1).
New in version 3:
- Writes a reconciliation inventory file, one row per VM listed on
  the node, with VM ID, name, status and template flag. That file is
  the input for a future 62 vs 53 style comparison, so the question
  can be answered from the file itself, no guessing from totals.
- Writes a v1 schema tfvars file when --tfvars-v1 is given, using
  the first data disk and first NIC only, with a warning in the
  summary when a VM has more than one data disk or NIC. The v1
  file matches the Terraform pack in terraform/, which uses the
  v1 schema. The default tfvars stays v2 schema (disks and
  network_devices as lists). Do not mix v1 tfvars with the v2
  module, and do not mix v2 tfvars with the v1 module.
Changes from version 1, kept from version 2:
- All disks and all NICs are captured, not only the first disk and NIC.
- Disk sizes are parsed without truncation: 1.5G stays 1.5, 1T is 1024 GB,
  512M is 0.5 GB. A size that cannot be parsed is None, never 0.
- CD-ROM and cloud-init devices are classified separately from data disks
  and are never chosen as the data disk. EFI disk and TPM state are also
  classified separately.
- Template status and configured sockets are exported. Absent values are
  None, distinguishable from zero, in CSV they are empty, in tfvars they
  are null or omitted, never a guessed default.
- A structured run summary is printed and written to a JSON file:
  requested, fetched, failed, excluded, template counts, with VM IDs
  and reasons. A partial run is marked PARTIAL, previous successful
  outputs are preserved, and the exit code is nonzero on fetch failure.
- Terraform strings are HCL-escaped with json.dumps. Unknown fields are
  preserved as null, never replaced by a default.
- TLS verification is explicit and OFF by default (verify=False), because
  Proxmox uses a self-signed certificate on port 8006. Suppressing the
  urllib3 warning is NOT certificate verification. Use --tls-verify to
  turn verification on, it will fail against the self-signed cert unless
  the cert is trusted. Say so plainly, do not present suppression as
  verification.
- Credentials come from an environment variable only. Errors are redacted
  so the token never appears in output. API access is GET only.

Read-only only. Only session.get, no POST, PUT, DELETE, no sudo,
no apply, no VM or host change.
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
    if raw is None or raw == "":
        return None
    text = str(raw).strip()
    if text in ("1", "true", "True"):
        return True
    if text in ("0", "false", "False"):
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
    # Proxmox treats a missing onboot key as 0, meaning do not start on
    # node boot. The bpg provider defaults on_boot to true when the
    # argument is omitted, so returning None here would make Terraform
    # propose false -> true for every VM with no onboot key. That is
    # exactly the 4x on_boot diff in the v3 plan. Missing means False.
    if value in (1, "1", True, "true"):
        return True
    return False


def parse_numa(value):
    # Same missing-key rule as onboot. Proxmox config key "numa", 1 is
    # true, 0 is false, missing is 0. The provider defaults cpu.numa
    # to false, so missing as False matches both live and provider.
    if value in (1, "1", True, "true"):
        return True
    return False


def parse_hotplugged(cfg):
    # bpg provider cpu.hotplugged maps to the Proxmox config key
    # "vcpus" (provider audit: cpu.hotplugged is PVE vcpus=N).
    # Proxmox: vcpus is the number of vCPUs plugged in when the VM
    # starts, max is sockets * cores. If vcpus is absent, Proxmox
    # starts sockets * cores and the provider default hotplugged is
    # 0, so missing means 0. The raw vcpus value is also exported
    # in the CSV so the next plan can be checked against it.
    value = parse_int_or_none(cfg.get("vcpus")) if cfg else None
    return value if value is not None else 0


def parse_ciupgrade(value):
    # Proxmox /config key "ciupgrade", the source of the bpg
    # provider initialization.upgrade attribute (provider
    # source: Upgrade CustomBool json:"ciupgrade,omitempty").
    # 0 is false, 1 is true. Missing means null, not false:
    # Proxmox defaults ciupgrade to true, and a VM with no
    # ciupgrade key has no initialization block in live state,
    # so omitting the block matches. Only a VM with ciupgrade
    # set, e.g. VM 149 with 0, gets a block.
    if value in (1, "1", True, "true"):
        return True
    if value in (0, "0", False, "false"):
        return False
    return None


def parse_started(status, listing):
    # Checked for the same missing-means-false trap as onboot.
    # It does not apply here. A missing status is unknown, not
    # stopped: /status/current always returns a status string for
    # a VM that exists, and a missing value means the status fetch
    # failed, which is already recorded as a failed VM. Returning
    # False would invent a stopped VM. So unknown stays None, the
    # module omits started, and the plan shows it instead of
    # silently starting a VM that may be stopped on purpose.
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
    lines.append("    template = " + hcl_value(vm["template"]))
    disks = []
    for d in vm["disks"]:
        if d["kind"] != "data":
            continue
        parts = []
        parts.append("interface = " + hcl_str(d["interface"]))
        parts.append("datastore_id = " + hcl_value(d["datastore"]))
        parts.append("size_gb = " + hcl_value(d["size_gb"]))
        parts.append("file_format = " + hcl_value(d["file_format"]))
        parts.append("iothread = " + hcl_value(d["iothread"]))
        parts.append("replicate = " + hcl_value(d.get("replicate")))
        disks.append("{" + ", ".join(parts) + "}")
    lines.append("    disks = [" + ", ".join(disks) + "]")
    nics = []
    for n in vm["nics"]:
        parts = []
        parts.append("interface = " + hcl_str(n["interface"]))
        parts.append("bridge = " + hcl_value(n["bridge"]))
        parts.append("model = " + hcl_value(n["model"]))
        parts.append("mac_address = " + hcl_value(n["mac_address"]))
        parts.append("firewall = " + hcl_value(n["firewall"]))
        nics.append("{" + ", ".join(parts) + "}")
    lines.append("    network_devices = [" + ", ".join(nics) + "]")
    lines.append("    ostype = " + hcl_value(vm["ostype"]))
    lines.append("    machine = " + hcl_value(vm["machine"]))
    lines.append("    bios = " + hcl_value(vm["bios"]))
    lines.append("    boot_order = " + hcl_value(vm["boot_order"]))
    lines.append("    agent_enabled = " + hcl_value(vm["agent_enabled"]))
    lines.append("    tags = " + hcl_value(vm["tags"]))
    return lines


def main(argv=None):
    parser = argparse.ArgumentParser(description="Fetch Proxmox VM config, read-only.")
    parser.add_argument("--host", default="ashwathama.opstree.net")
    parser.add_argument("--node", default="op-srv-01")
    parser.add_argument("--out", default="out/ashwathama_vms_config.csv")
    parser.add_argument("--disks-out", default="out/ashwathama_vms_disks.csv")
    parser.add_argument("--nics-out", default="out/ashwathama_vms_nics.csv")
    parser.add_argument("--tfvars", default="vms.auto.tfvars")
    parser.add_argument("--tfvars-v1", default=None,
                        help="Also write a v1 schema tfvars file for the terraform/ pack, e.g. vms-v1.auto.tfvars. Uses first data disk and first NIC only.")
    parser.add_argument("--tfvars-v1plus", default=None,
                        help="Also write a v1-plus schema tfvars file, e.g. vms-v1plus.auto.tfvars. v1 fields plus per-VM cpu_type, scsi_hardware, on_boot, started, cpu_numa, cpu_hotplugged, nic_queues, file_format, replicate, iothread, firewall, cdrom_file_id, cdrom_interface, cpu_affinity, description, hotplug, initialization_upgrade. This is the file the terraform/ pack uses.")
    parser.add_argument("--inventory-out", default="out/ashwathama_vms_inventory.csv",
                        help="Reconciliation inventory: one row per listed VM, with VM ID, name, status and template flag.")
    parser.add_argument("--summary-out", default="out/fetch_summary.json")
    parser.add_argument("--token-env", default="PVE_TOKEN_ASHWATHAMA")
    parser.add_argument("--tls-verify", action="store_true",
                        help="Verify the TLS certificate. Default is OFF, see the warning printed at start.")
    args = parser.parse_args(argv)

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
        "host": args.host,
        "node": args.node,
        "tls_verify": verify,
        "requested": 0,
        "fetched": 0,
        "failed": [],
        "excluded": [],
        "templates": [],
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
        cpu = parse_int_or_none(cfg.get("cores", listing.get("cpus")))
        sockets = parse_int_or_none(cfg.get("sockets"))
        mem_mb = parse_int_or_none(cfg.get("memory"))
        ostype = str(cfg.get("ostype", "") or "") or None
        machine = str(cfg.get("machine", "") or "") or None
        bios = str(cfg.get("bios", "") or "") or None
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
        first_data_disk = data_disks[0] if data_disks else None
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
            "Data Disks": len(data_disks),
            "Primary Disk Ambiguous": ambiguous,
            "Disk Interfaces": ";".join(d["interface"] for d in disks),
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

        if template:
            summary["excluded"].append({"vmid": vmid, "reason": "template, excluded from tfvars"})
            continue
        if ambiguous:
            summary["excluded"].append({"vmid": vmid, "reason": "multiple data disks, primary disk ambiguous, see disks CSV, not silently chosen"})
            continue
        if not data_disks:
            summary["excluded"].append({"vmid": vmid, "reason": "no data disk found, see disks CSV"})
            continue

        tfvars_vms[str(vmid)] = {
            "name": name, "node": args.node, "cpu": cpu, "sockets": sockets,
            "memory_mb": mem_mb, "template": False, "disks": data_disks,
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
            v1_lines.append("    tags = " + hcl_value(vm["tags"]))
            v1_lines.append("  }")
        v1_lines.append("}")
        write_text_atomic(out_tfvars_v1, "\n".join(v1_lines) + "\n")
    if out_tfvars_v1plus:
        v1p_lines = ["vms = {"]
        for vm_id in sorted(tfvars_vms, key=int):
            vm = tfvars_vms[vm_id]
            data_disk = next((d for d in vm["disks"] if d["kind"] == "data"), None)
            nic = vm["nics"][0] if vm["nics"] else None
            size = data_disk["size_gb"] if data_disk else None
            if size is not None and float(size).is_integer():
                size = int(size)
            v1p_lines.append(f"  {hcl_str(vm_id)} = {{")
            v1p_lines.append("    name = " + hcl_str(vm["name"]))
            v1p_lines.append("    node = " + hcl_str(vm["node"]))
            v1p_lines.append("    description = " + hcl_value(vm.get("description")))
            v1p_lines.append("    hotplug = " + hcl_value(vm.get("hotplug")))
            v1p_lines.append("    cpu = " + hcl_value(vm["cpu"]))
            v1p_lines.append("    cpu_affinity = " + hcl_value(vm.get("cpu_affinity")))
            v1p_lines.append("    initialization_upgrade = " + hcl_value(vm.get("initialization_upgrade")))
            v1p_lines.append("    cpu_type = " + hcl_value(vm.get("cpu_type")))
            v1p_lines.append("    scsi_hardware = " + hcl_value(vm.get("scsi_hardware")))
            v1p_lines.append("    on_boot = " + hcl_value(vm.get("on_boot")))
            v1p_lines.append("    started = " + hcl_value(vm.get("started")))
            v1p_lines.append("    cpu_numa = " + hcl_value(vm.get("cpu_numa")))
            v1p_lines.append("    cpu_hotplugged = " + hcl_value(vm.get("cpu_hotplugged")))
            v1p_lines.append("    nic_queues = " + hcl_value(vm.get("nic_queues")))
            v1p_lines.append("    memory_mb = " + hcl_value(vm["memory_mb"]))
            v1p_lines.append("    disk_gb = " + hcl_value(size))
            v1p_lines.append("    datastore_id = " + hcl_value(data_disk["datastore"] if data_disk else None))
            v1p_lines.append("    file_format = " + hcl_value(data_disk["file_format"] if data_disk else None))
            v1p_lines.append("    replicate = " + hcl_value(data_disk["replicate"] if data_disk else None))
            v1p_lines.append("    iothread = " + hcl_value(data_disk["iothread"] if data_disk else None))
            v1p_lines.append("    bridge = " + hcl_value(nic["bridge"] if nic else None))
            v1p_lines.append("    firewall = " + hcl_value(nic["firewall"] if nic else None))
            v1p_lines.append("    cdrom_file_id = " + hcl_value(vm.get("cdrom_file_id")))
            v1p_lines.append("    cdrom_interface = " + hcl_value(vm.get("cdrom_interface")))
            v1p_lines.append("    ostype = " + hcl_value(vm["ostype"]))
            v1p_lines.append("    machine = " + hcl_value(vm["machine"]))
            v1p_lines.append("    tags = " + hcl_value(vm["tags"]))
            v1p_lines.append("  }")
        v1p_lines.append("}")
        write_text_atomic(out_tfvars_v1plus, "\n".join(v1p_lines) + "\n")
    write_text_atomic(out_summary, json.dumps(summary, indent=2) + "\n")

    print(f"Requested: {summary['requested']}, fetched: {summary['fetched']}, failed: {len(summary['failed'])}, excluded: {len(summary['excluded'])}, templates: {len(summary['templates'])}")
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
    print(f"Wrote {len(tfvars_vms)} VMs to {out_tfvars}")
    if out_tfvars_v1:
        print(f"Wrote {len(tfvars_vms)} VMs to {out_tfvars_v1} (v1 schema, first disk and first NIC only)")
    if out_tfvars_v1plus:
        print(f"Wrote {len(tfvars_vms)} VMs to {out_tfvars_v1plus} (v1-plus schema, per-VM cpu_type, scsi_hardware, on_boot, started, cpu_numa, cpu_hotplugged, nic_queues, file_format, replicate, iothread, firewall, cdrom_file_id, cdrom_interface, cpu_affinity, description, hotplug, initialization_upgrade)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
