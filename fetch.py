#!/usr/bin/env python3
"""Fetch live VM config from Proxmox, read-only, and write enriched exports.

Usage, on Vishal's laptop, where the token lives:
  export PVE_TOKEN_ASHWATHAMA='vishal@pam!vishal_read_only=<secret>'
  python3 fetch.py --host ashwathama.opstree.net --node op-srv-01 --out out/ashwathama_vms_config.csv --tfvars vms.auto.tfvars --tfvars-v1 vms-v1.auto.tfvars --inventory-out out/ashwathama_vms_inventory.csv

This is version 3.11, 2026-12-04, based on version 3.10.
New in version 3.11, v14, 3-site pack, plain Terraform, S3 state:
- --site ashwathama | hercules | hanuman. One flag picks the site
  instead of hardcoding Ashwathama only. Ashwathama is the default
  when --site is omitted, so every existing command keeps working.
  Each site has its own host IP, node and token env var, see SITES.
  Ashwathama: 192.168.10.211, node op-srv-01, token env
  PVE_TOKEN_ASHWATHAMA. Hercules: 192.168.10.212, node UNKNOWN,
  token env PVE_TOKEN_HERCULES. Hanuman: 192.168.10.213, node
  UNKNOWN, token env PVE_TOKEN_HANUMAN. The node names for
  Hercules and Hanuman have not been discovered yet, they are
  NOT guessed here: --site hercules or --site hanuman without
  --node exits with an error and tells you to pass --node with
  the discovered node name. --host and --node always override
  the site defaults when given explicitly. Output paths also
  default per site, out/<site>_vms_config.csv and so on, so a
  Hercules fetch never overwrites the Ashwathama files.
  Example, after the Hercules node is discovered:
    export PVE_TOKEN_HERCULES='vishal@pam!token=<secret>'
    python3 fetch.py --site hercules --node <node name> --tfvars-v1plus hercules-v1plus.auto.tfvars
  Then copy hercules-v1plus.auto.tfvars to
  terraform/hercules/vms.auto.tfvars and run terraform fmt.

This is version 3.10, 2026-12-04, based on version 3.9.
New in version 3.10, readable tfvars format:
- disks, network_devices and tags are written one item per line,
  one field per line inside each disk/NIC object, closing bracket
  on its own line, instead of one long single line. Vishal asked
  for this 2026-12-04, the single-line disks and tags were hard
  to read. Values are identical, only whitespace changes. Field
  keys use a single space, the same style fetch.py already uses
  for every other field, and terraform fmt aligns them, verified
  2026-12-04: fmt keeps the multi-line disks and tags and only
  aligns the equals signs. Empty tags stay
  tags = [] on one line. The uploaded v13 tfvars was reformatted
  the same way and verified value-identical, 59 entries, 55 VMs
  plus 4 templates, before this change was made to fetch.py, so
  the next fetch generates the readable format directly and does
  not overwrite the pretty file with single-line lists again.
- Note the live fetch 2026-12-04 requested only 59 VMs, templates
  101, 125, 127, 157 only. Templates 103, 106, 108 are not in the
  live Proxmox listing that day, so 59 is the correct total for
  that day, plan 59 to import, 2 to change. See IMPORT-62.md.

This is version 3.9, 2026-12-04, based on version 3.8.
New in version 3.9, v13, fixing the v12 template plan:
- The v12 local plan was 59 to import, 0 to add, 5 to change,
  0 to destroy, not the expected 62 to import, 2 to change.
  The 3 extra changes were templates 101, 125 and 127, all
  on_boot true -> false. Live Proxmox has onboot set on those
  3 templates, the other 4 templates have no onboot key, so
  False. The v12 module forced on_boot false and started
  false for every template, which disagreed with live for
  those 3. That force was the bug, not the fetch: fetch.py
  already captures on_boot per template from /config with
  parse_onboot, and started per template from /status/current
  with parse_started, exactly as for VMs, and writes both
  into the templates map. No fetch logic changed in 3.9,
  only this note. The module now uses the live on_boot and
  started values for templates, same as for VMs. A template
  with on_boot true does not start: template = true means
  Proxmox never starts it, and live started is false for all
  7 templates, their status is stopped. Only template = true
  is forced for the templates map now.
- The 59 import count in the v12 plan is also explained in
  IMPORT-62.md: the import blocks in terraform/main.tf cover
  all 7 templates, for_each over var.templates, verified by
  reading main.tf in v13. 62 total resources, 59 import and
  5 change with 2 overlap (VM 139 and VM 168 are imported
  and changed) means 3 resources were in change but not in
  import, which only happens when they are already in local
  state on the laptop. Check with terraform state list in
  terraform/ before planning, see IMPORT-62.md.

This is version 3.8, 2026-12-04, based on version 3.7.
New in version 3.8, v12, importing the 7 templates and the RAM override:
- Templates are no longer excluded. The 7 templates proven by
  the live fetch 2026-12-03, 101, 103, 106, 108, 125, 127, 157,
  are fetched the same way as VMs, from /config and
  /status/current, per template, no guessed values, and written
  into a separate "templates" map in the tfvars files, never
  into the "vms" map. A template in the vms map would make
  Terraform try to start it as a regular VM. The module
  sets template = true for entries in the templates map and
  uses the live on_boot and started values per template, see
  v13: v12 forced on_boot false and started false for all
  templates, and the v12 plan showed on_boot true -> false
  for templates 101, 125 and 127, whose live onboot is set.
  The v1plus file now
  carries both maps, vms = {...} and templates = {...}, so
  one cp copies both into terraform/. The v1 legacy file
  stays VMs only. The summary prints templates_in_tfvars.
- RAM override, VM 139 and VM 168, from Vishal screenshots
  2026-12-04. VM 139: original white 2 GB, pending orange
  4 GB. VM 168: original white 4 GB, pending orange 2 GB.
  Live /config already holds the pending values, 139 is 4096
  and 168 is 2048, because the change was made in Proxmox
  but the VMs were not restarted. RAM_OVERRIDE maps 139 to
  2048 and 168 to 4096, the original white values, and fetch
  writes the override into tfvars, not the live config value.
  The config CSV keeps both: RAM MB is the tfvars value,
  RAM MB Live is the live config value, RAM Override is true
  only for those two VMs. The summary records ram_overrides
  with live and tfvars values. This is a manual override,
  not a live capture: if the VMs are restarted, the pending
  values apply, and the override must be removed from
  fetch.py first, or Terraform will set RAM back to the
  original values on the next apply. See IMPORT-62.md.
- The v1plus schema changes in v12: the file now has a
  templates map after the vms map, and the RAM override is
  applied to VM 139 and VM 168. A v11 v1plus tfvars does
  NOT fit the v12 module for templates, it has no templates
  map, regenerate it. A v11 file still validates for the 55
  VMs, because templates defaults to an empty map, but the
  7 templates would not be imported.
This is version 3.7, 2026-12-04, based on version 3.6.
New in version 3.7, v11, fixing the v10 plan (55 to import, 1 to change):
- Do NOT apply v10. The v10 plan wanted, on VM 100 only, a
  + memory block, dedicated 512, floating 0, keep_hugepages
  false, shared 0. Backup and agent are fixed, bios and disks
  match, no other diffs. The 403 lines at the end of the plan
  are expected VM.Monitor warnings, ignore them.
- Live config for VM 100, curl 2026-12-04, /nodes/op-srv-01/
  qemu/100/config, grep memory, balloon, agent, bios, machine:
  only "agent": "1" and "memory": "512", plus an smbios1 uuid.
  No balloon key, no bios key, no machine key. CSV row for
  VM 100: RAM MB 512, Agent Enabled True, BIOS blank, Machine
  blank. tfvars for VM 100: memory_mb 512. The value 512 is
  correct in live, in the CSV and in tfvars. The provider
  import did not populate the memory block in state for this
  VM, so Terraform wants to add a block that is already live.
  It is a provider import gap, not a real RAM change.
- fetch.py now writes memory_ignore per VM into the v1plus
  tfvars and the config CSV. It is true only for VM 100,
  false for every other VM, never guessed, never copied.
  The module declares the memory block only when
  memory_ignore is false. For VM 100 the block is omitted,
  so Terraform leaves live RAM 512 untouched. For the other
  54 VMs the block is declared exactly as before.
- To change VM 100 RAM later, remove the flag first, or the
  change will not be applied. That is written in IMPORT-55.md.
This is version 3.6, 2026-12-04, based on version 3.5.
New in version 3.6, v10, fixing the v9 plan (55 to import, 2 to change):
- Do NOT apply v9. The v9 plan wanted, on VM 100, disk scsi1
  backup false -> true, and a + memory block, dedicated 512.
  On VM 118 it wanted a + agent block, enabled true.
  No other diffs. Bios and disk sizes now matched.
- fetch.py now writes disk backup per disk into the v1plus
  tfvars disks list. backup=0 in the disk option string is
  false, backup=1 is true, a missing backup key is null,
  never guessed. VM 100 scsi1 live is backup=0, see the
  Proxmox screenshot 2026-12-04, scsi0 has no backup key,
  so it stays null and the provider default applies.
- fetch.py now writes agent_enabled per VM into the v1plus
  tfvars. /config key "agent": 1 or enabled=1 is true,
  0 or enabled=0 is false, missing is null, never forced
  true. VM 118 live agent is off or absent, so its tfvars
  agent_enabled is false or null and the module omits the
  agent block. A normal VM with agent 1 keeps agent true.
- The v1plus schema changes in v10: disks entries gain a
  backup field, and agent_enabled is added per VM. A v9
  v1plus tfvars does NOT fit the v10 module, regenerate it.
- Memory capture is NOT changed in v10. VM 100 memory_mb
  is already 512, matching the Proxmox screenshot, so the
  + memory block in the v9 plan is not explained by the
  tfvars values alone. If it persists in the v10 plan, paste
  the full VM 100 block and the qm config 100 memory,
  balloon and agent lines, see IMPORT-55.md.
This is version 3.5, 2026-12-04, based on version 3.4.
New in version 3.5, v9, fixing the v8 plan (55 to import, 4 to change):
- Do NOT apply v8. The v8 module declared only one disk, scsi0,
  so the v8 plan wanted to delete every second disk: VM 100 scsi1
  700 GB, VM 118 scsi1 50 GB and scsi2 50 GB, VM 146 scsi1 50 GB,
  VM 160 scsi1 50 GB. The v9 module declares every data disk.
- fetch.py now writes ALL data disks per VM into the v1plus
  tfvars, as a disks list, not just the primary disk. The
  PRIMARY_DISK override still decides which disk is primary
  for the legacy v1 file, but the v1plus file and the v2 file
  now carry every data disk, so Terraform no longer proposes
  a disk removal.
- bios is now captured per VM from /config key "bios", e.g.
  VM 118 live "ovmf", VM 100 live "seabios". Missing means
  null, never a guessed seabios. The v8 plan showed VM 118
  bios ovmf -> seabios because bios was never captured.
- The v1plus schema changes in v9: the single disk fields
  disk_gb, datastore_id, file_format, replicate and iothread
  are replaced by the disks list, and bios is added. The v1
  file is unchanged, first disk and first NIC only, and is
  not used by terraform/. Do not mix a v8 v1plus tfvars with
  the v9 module, regenerate it with fetch.py 3.5 on the laptop.
This is version 3.4, 2026-12-04, based on version 3.3.
New in version 3.4:
- PRIMARY_DISK override for multi-disk VMs, confirmed by Vishal
  2026-12-03: VM 100 main disk 30 GB on scsi0, other disk 700 GB
  is backup, all VM backups land there; VM 118, VM 146 and VM 160
  have the OS on scsi0. When a multi-disk VM is in PRIMARY_DISK,
  scsi0 is used as the primary disk in tfvars, the second disk
  is NOT in Terraform, all disks are still recorded in the disks
  CSV, and the run summary warns to check the plan for a disk
  removal before apply. A multi-disk VM not in PRIMARY_DISK is
  still excluded as ambiguous, never silently chosen.
- Disk sizes, datastores and formats are never hardcoded here.
  They come from the live Proxmox fetch on the laptop that runs
  the plan. The override only chooses the interface, scsi0.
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

# Primary disk override, confirmed by Vishal 2026-12-03.
# VM 100: main disk 30 GB, other disk 700 GB is backup, all VM
# backups land there. VM 118, VM 146, VM 160: OS is on scsi0.
# Only the interface is fixed here. Size, datastore and format
# come from the live fetch, never from a hardcoded value.
PRIMARY_DISK = {"100": "scsi0", "118": "scsi0", "146": "scsi0", "160": "scsi0"}

# Memory ignore, VM 100 only, confirmed by live evidence 2026-12-04.
# v10 plan: 55 to import, 1 to change, only VM 100, only a
# + memory block, dedicated 512. Live /config for VM 100 has
# only "memory": "512" and "agent": "1", no balloon key, no bios
# key, no machine key. CSV and tfvars both say RAM 512. The value
# is correct, the provider import did not populate the memory
# block in state for this VM. The module omits the memory block
# only for a VM in this set, so live RAM stays 512 untouched.
# Every other VM keeps memory managed as before. To change VM 100
# RAM later, remove VM 100 from this set first.
MEMORY_IGNORE_VM_IDS = {100}

# RAM override, VM 139 and VM 168 only, confirmed by Vishal
# screenshots 2026-12-04. VM 139: original white 2 GB, pending
# orange 4 GB. VM 168: original white 4 GB, pending orange 2 GB.
# Live /config already holds the pending values, 139 is 4096
# and 168 is 2048, because the change was made in Proxmox but
# the VMs were not restarted. The override writes the original
# white values into tfvars, 139 is 2048 and 168 is 4096, so
# Terraform manages the original RAM, not the pending value.
# Every other VM keeps the live config value, never copied
# from these two. If the VMs are restarted, the pending values
# apply, and this override must be removed first, or the next
# apply will set RAM back to the original values. The live
# value is kept in the CSV as RAM MB Live and in the summary
# as ram_overrides, so the override is visible, not hidden.
RAM_OVERRIDE = {139: 2048, 168: 4096}



# Sites, v14, 2026-12-04. Three separate Proxmox clusters, not
# dev/staging/prod. Host IPs are known, node names for Hercules
# and Hanuman are NOT known yet and are not guessed: None here
# means --site hercules or --site hanuman must be given --node.
# Token env vars are per site, so a token for one site is never
# sent to another site by mistake.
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
    # Proxmox /config key "agent". Forms seen in the wild: "1",
    # "0", "enabled=1", "enabled=0", "1,fstrim_cloned_disks=1".
    # Missing key means null, never forced true: the v9 plan
    # showed a + agent block on VM 118 because the module
    # always set agent enabled true, while live 118 has no
    # agent. A null here means the module omits the block.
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


def parse_bios(value):
    # Proxmox /config key "bios", e.g. "seabios" or "ovmf".
    # Missing or empty means null, never a guessed seabios:
    # the v8 plan showed VM 118 live ovmf -> seabios because
    # bios was never captured and the provider defaulted to
    # seabios. A null bios in tfvars means the module omits
    # it and the provider default applies, which is visible
    # in the plan, not hidden by a guessed default.
    if value is None:
        return None
    text = str(value).strip()
    return text if text else None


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


def hcl_disk_lines(disks, indent="    "):
    """One data disk per block, one field per line, readable format.

    Version 3.10, 2026-12-04: disks were one long single line, which
    Vishal asked to expand. Field keys use a single space, the
    same style fetch.py already uses for every other field.
    Run terraform fmt to align them, it keeps the multi-line
    disks and tags and only aligns the equals signs.
    """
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
    """One tag per line, closing bracket on its own line.

    Version 3.10, 2026-12-04: tags were one long single line, which
    Vishal asked to expand. Empty tags stay on one line, tags = [].
    """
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

    # v14, --site resolution. No --site means ashwathama, so every
    # existing command keeps its old defaults. An explicit flag
    # always wins over the site default. Hercules and Hanuman have
    # no node in SITES, so they need --node, the node is never
    # guessed from Ashwathama or from a provider default.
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
        # For tfvars, ALL data disks are managed. v8 kept only
        # the primary disk, so the v8 plan wanted to delete the
        # second disks of VM 100, 118, 146 and 160. The primary
        # disk override still decides the primary for the legacy
        # v1 file, which keeps first disk only, but the v2 and
        # v1plus files carry every data disk.
        tfvars_disks = data_disks
        cpu = parse_int_or_none(cfg.get("cores", listing.get("cpus")))
        sockets = parse_int_or_none(cfg.get("sockets"))
        live_mem_mb = parse_int_or_none(cfg.get("memory"))
        # RAM override, VM 139 and VM 168 only, see RAM_OVERRIDE.
        # Live /config holds the pending values, 139 is 4096 and
        # 168 is 2048, because the change was made in Proxmox but
        # the VMs were not restarted. mem_mb below is the value
        # written into tfvars, the original white values. The
        # live value is kept in RAM MB Live and in the summary,
        # so the override is visible, not hidden.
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

        # Templates and VMs share the same validation: a data disk
        # must exist, and a multi-disk VM or template must have a
        # confirmed primary disk, never a silently chosen one.
        # Templates go into the templates map, never the vms map.
        # A template in the vms map would make Terraform try to
        # start it as a regular VM. The module sets template
        # true for the templates map and uses the live on_boot
        # and started values per template, see terraform/main.tf.
        # v12 forced on_boot false and started false for all
        # templates, and the v12 plan showed on_boot true -> false
        # for templates 101, 125 and 127, whose live onboot is
        # set. A template with on_boot true does not start,
        # template = true stops Proxmox starting it.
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
        # v12: one file, two maps. vms = {...} then templates = {...}.
        # Both use hcl_v1plus_entry, the field set of the root vms
        # and templates variables in terraform/variables.tf. Copy
        # this one file to terraform/vms.auto.tfvars, it carries
        # both maps, no second copy step for templates.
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
