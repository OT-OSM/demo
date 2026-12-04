#!/usr/bin/env python3
"""Build the sheet CSV from fetch.py output, offline, no Proxmox call.

Usage, after running fetch.py:
  python3 sheet.py --in out/ashwathama_vms_config.csv --disks out/ashwathama_vms_disks.csv --out out/ashwathama_vms_sheet.csv
Output is the 28 sheet columns in sheet order. Weekly CPU/RAM, storage use,
costing and Backup Status stay blank: fetch.py does not collect them, and
a guessed value is worse than a blank one.
"""
import argparse
import csv
import re
import sys
from datetime import date

SHEET_COLUMNS = [
    "S. N", "VM ID", "VM Name", "Tool", "Team", "IP Address", "CPU",
    "CPU Last Week %", "CPU Avg Utilized %", "CPU Current Week %",
    "RAM GB", "RAM Last Week %", "RAM Avg Utilized %", "RAM Current Week %",
    "RAM Utilized GB", "HDD GB", "Storage %", "Storage Last Week %",
    "Storage Average Last Week %", "Storage Current Week %",
    "Storage Utilized GB", "VM Costing", "O.S.", "Backup Status",
    "Owner", "Date Created", "Duration", "Remarks",
]

IP_RE = re.compile(r"^\d+\.\d+\.\d+\.\d+$")
DATE_RE = re.compile(r"^(\d{2})-(\d{2})-(\d{2,4})$")
OS_MAP = {
    "ubuntu-24": "Ubuntu 24.04",
    "ubuntu-22": "Ubuntu 22.04",
    "ubuntu-20": "Ubuntu 20.04",
    "ubuntu": "Ubuntu",
    "debian-12": "Debian 12",
    "debian-11": "Debian 11",
}


def split_tags(raw):
    return [t.strip() for t in re.split(r"[;,]", str(raw or "")) if t.strip()]


def tag_ip(tags):
    for tag in tags:
        if IP_RE.match(tag):
            return tag
        if tag.startswith("ip-") and IP_RE.match(tag[3:]):
            return tag[3:]
    return ""


def tag_os(tags):
    for tag in tags:
        if tag in OS_MAP:
            return OS_MAP[tag]
    return ""


def tag_owner(tags):
    for tag in tags:
        if tag.endswith("-opstree"):
            name = tag[: -len("-opstree")]
            return " ".join(p.capitalize() for p in name.split("-") if p)
        if tag.endswith("-opstree-com"):
            name = tag[: -len("-opstree-com")]
            return " ".join(p.capitalize() for p in name.split("-") if p)
    return ""


def tag_date(tags):
    for tag in tags:
        m = DATE_RE.match(tag)
        if m:
            day, month, year = m.group(1), m.group(2), m.group(3)
            if len(year) == 2:
                year = "20" + year
            try:
                parsed = date(int(year), int(month), int(day))
            except ValueError:
                continue
            return parsed, f"{day}/{month}/{year[2:]}"
    return None, ""


def name_tool_team(name):
    parts = str(name or "").split("-")
    if len(parts) >= 5:
        return parts[4], parts[3]
    return "", ""


def load_disk_totals(path):
    totals = {}
    if not path:
        return totals
    try:
        with open(path, newline="", encoding="utf-8-sig") as f:
            for row in csv.DictReader(f):
                if (row.get("Kind") or "").strip() != "data":
                    continue
                vmid = (row.get("VM ID") or "").strip()
                size = (row.get("Size GB") or "").strip()
                if not vmid or not size:
                    continue
                try:
                    totals[vmid] = totals.get(vmid, 0.0) + float(size)
                except ValueError:
                    continue
    except FileNotFoundError:
        return totals
    return totals


def main(argv=None):
    parser = argparse.ArgumentParser(description="Generate the sheet CSV from fetch.py output.")
    parser.add_argument("--in", dest="inp", default="out/ashwathama_vms_config.csv")
    parser.add_argument("--disks", default="out/ashwathama_vms_disks.csv")
    parser.add_argument("--out", default="out/ashwathama_vms_sheet.csv")
    parser.add_argument("--date", default=None, help="Reference date YYYY-MM-DD for Duration, default is today.")
    args = parser.parse_args(argv)

    if args.date:
        ref = date.fromisoformat(args.date)
    else:
        ref = date.today()

    disk_totals = load_disk_totals(args.disks)
    with open(args.inp, newline="", encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))

    rows.sort(key=lambda r: int(r.get("VM ID") or 0))
    out_rows = []
    for index, row in enumerate(rows, start=1):
        vmid = (row.get("VM ID") or "").strip()
        name = (row.get("VM Name") or "").strip()
        tags = split_tags(row.get("Tags", ""))
        tool, team = name_tool_team(name)
        created, created_text = tag_date(tags)
        duration = (ref - created).days if created else ""
        hdd = disk_totals.get(vmid)
        if hdd is not None and float(hdd).is_integer():
            hdd = int(hdd)
        template = str(row.get("Template", "") or "").strip().lower() in ("true", "1", "yes")
        out_rows.append({
            "S. N": index,
            "VM ID": vmid,
            "VM Name": name,
            "Tool": tool,
            "Team": team,
            "IP Address": tag_ip(tags),
            "CPU": row.get("CPU", ""),
            "CPU Last Week %": "",
            "CPU Avg Utilized %": "",
            "CPU Current Week %": "",
            "RAM GB": row.get("RAM GB", ""),
            "RAM Last Week %": "",
            "RAM Avg Utilized %": "",
            "RAM Current Week %": "",
            "RAM Utilized GB": "",
            "HDD GB": hdd if hdd is not None else "",
            "Storage %": "",
            "Storage Last Week %": "",
            "Storage Average Last Week %": "",
            "Storage Current Week %": "",
            "Storage Utilized GB": "",
            "VM Costing": "",
            "O.S.": tag_os(tags),
            "Backup Status": "",
            "Owner": tag_owner(tags),
            "Date Created": created_text,
            "Duration": duration,
            "Remarks": "template" if template else "",
        })

    with open(args.out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=SHEET_COLUMNS)
        writer.writeheader()
        writer.writerows(out_rows)
    print(f"Wrote {len(out_rows)} VMs to {args.out}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
