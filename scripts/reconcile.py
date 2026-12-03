#!/usr/bin/env python3
"""Reconcile two Ashwathama VM exports by VM ID, offline, no Proxmox call.

Usage, CSV files (original):
  python3 reconcile.py --old ashwathama_vms_2026-11-30_142407_121043_PARTIAL.csv \
    --new out/ashwathama_vms_config.csv --out reconciliation.csv

Usage, List B pasted TSV and List A tfvars (2026-12-03):
  python3 reconcile.py --old M2/list-b-30-nov-pasted.tsv --old-format tsv \
    --new /path/to/vms.auto.tfvars --new-format tfvars --out reconciliation.csv

Formats:
  csv: header with "VM ID", "VM Name", "Status", "Node", "Template".
  tsv: header serial, vmid, name, status, cpu, ram_gb, disk_gb, date_created.
  tfvars: vms map, "id" = { name, cpu, memory_mb, disk_gb, ... }.
    RAM is memory_mb / 1024, compared with a 0.11 GB tolerance for
    the one decimal place in the 30 Nov list.

The old file is the 30 Nov run, the new file is the 3 Dec fetch.py run.
Both files must be present. This script does not fetch anything live.
It reports added IDs, removed IDs, common IDs, and for common IDs any
change in name, cpu, RAM or disk. It does not infer a reason from
totals alone. Missing serial rows in a pasted list are NOT filled in:
added and removed are reported against the rows actually present,
and the caller must report missing serials separately.
"""
import argparse
import csv
import re
import sys


def load_csv(path, id_col="VM ID"):
    rows = {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f)
        for row in reader:
            vm_id = (row.get(id_col) or "").strip()
            if vm_id.isdigit():
                rows[vm_id] = row
    return rows


def load_tsv(path):
    rows = {}
    with open(path, newline="", encoding="utf-8-sig") as f:
        reader = csv.DictReader(f, delimiter="\t")
        for row in reader:
            vm_id = (row.get("vmid") or "").strip()
            if vm_id.isdigit():
                rows[vm_id] = {
                    "VM ID": vm_id,
                    "VM Name": row.get("name", ""),
                    "Status": row.get("status", ""),
                    "Node": "op-srv-01",
                    "Template": "",
                    "CPU": row.get("cpu", ""),
                    "RAM GB": row.get("ram_gb", ""),
                    "Disk GB": row.get("disk_gb", ""),
                    "Date Created": row.get("date_created", ""),
                }
    return rows


def load_tfvars(path):
    text = open(path, encoding="utf-8").read()
    rows = {}
    blocks = re.findall(r'"(\d+)"\s*=\s*\{(.*?)\n  \}', text, re.S)
    for vm_id, body in blocks:
        def get(pat):
            m = re.search(pat, body)
            return m.group(1) if m else ""
        name = get(r'name\s*=\s*"([^"]*)"')
        cpu = get(r'cpu\s*=\s*(\d+)')
        memory_mb = get(r'memory_mb\s*=\s*(\d+)')
        disk_gb = get(r'disk_gb\s*=\s*(\d+)')
        ram_gb = ""
        if memory_mb.isdigit():
            ram_gb = str(int(memory_mb) / 1024)
        rows[vm_id] = {
            "VM ID": vm_id,
            "VM Name": name,
            "Status": "",
            "Node": get(r'node\s*=\s*"([^"]*)"'),
            "Template": "",
            "CPU": cpu,
            "RAM GB": ram_gb,
            "Disk GB": disk_gb,
            "Tags": body,
        }
    return rows


LOADERS = {"csv": load_csv, "tsv": load_tsv, "tfvars": load_tfvars}


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--old", required=True)
    parser.add_argument("--new", required=True)
    parser.add_argument("--old-format", choices=LOADERS, default="csv")
    parser.add_argument("--new-format", choices=LOADERS, default="csv")
    parser.add_argument("--out", default="reconciliation.csv")
    args = parser.parse_args()

    old = LOADERS[args.old_format](args.old)
    new = LOADERS[args.new_format](args.new)
    old_ids = set(old)
    new_ids = set(new)
    added = sorted(new_ids - old_ids, key=int)
    removed = sorted(old_ids - new_ids, key=int)
    common = sorted(old_ids & new_ids, key=int)

    print(f"Old file: {args.old}: {len(old_ids)} unique IDs")
    print(f"New file: {args.new}: {len(new_ids)} unique IDs")
    print(f"Added in new: {len(added)}: {', '.join(added) if added else 'none'}")
    print(f"Removed in new: {len(removed)}: {', '.join(removed) if removed else 'none'}")
    print(f"Common: {len(common)}")

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["VM ID", "Change", "Old Name", "New Name", "Old Status", "New Status", "Old CPU", "New CPU", "Old RAM GB", "New RAM GB", "Old Disk GB", "New Disk GB"])
        for vm_id in added:
            r = new[vm_id]
            writer.writerow([vm_id, "added", "", r.get("VM Name", ""), "", r.get("Status", ""), "", r.get("CPU", ""), "", r.get("RAM GB", ""), "", r.get("Disk GB", "")])
        for vm_id in removed:
            r = old[vm_id]
            writer.writerow([vm_id, "removed", r.get("VM Name", ""), "", r.get("Status", ""), "", r.get("CPU", ""), "", r.get("RAM GB", ""), "", r.get("Disk GB", "")])
        for vm_id in common:
            o, n = old[vm_id], new[vm_id]
            changes = []
            if (o.get("VM Name", "") or "") != (n.get("VM Name", "") or ""):
                changes.append("name")
            if (o.get("Status", "") or "") and (n.get("Status", "") or "") and o.get("Status") != n.get("Status"):
                changes.append("status")
            if (o.get("CPU", "") or "") != (n.get("CPU", "") or ""):
                changes.append("cpu")
            try:
                if abs(float(o.get("RAM GB") or 0) - float(n.get("RAM GB") or 0)) > 0.11:
                    changes.append("ram")
            except ValueError:
                pass
            if (o.get("Disk GB", "") or "") != (n.get("Disk GB", "") or ""):
                changes.append("disk")
            writer.writerow([vm_id, "common" + ("; changed: " + ",".join(changes) if changes else ""), o.get("VM Name", ""), n.get("VM Name", ""), o.get("Status", ""), n.get("Status", ""), o.get("CPU", ""), n.get("CPU", ""), o.get("RAM GB", ""), n.get("RAM GB", ""), o.get("Disk GB", ""), n.get("Disk GB", "")])
            if changes:
                print(f"MISMATCH {vm_id}: {', '.join(changes)} old RAM {o.get('RAM GB')} new RAM {n.get('RAM GB')} old CPU {o.get('CPU')} new CPU {n.get('CPU')}")
    print(f"Wrote {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
