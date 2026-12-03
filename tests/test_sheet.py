#!/usr/bin/env python3
"""Offline tests for sheet.py. No network, no Proxmox, no live data.

Run: python3 -m unittest discover -s tests -v
Uses synthetic fetch.py output only, with --date fixed so Duration
is reproducible.
"""
import csv
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import sheet

FETCH_HEADER = ["VM ID", "VM Name", "Node", "Status", "Template", "CPU", "Sockets",
                "RAM MB", "RAM GB", "Data Disks", "OS Type", "Machine", "BIOS",
                "Boot Order", "Agent Enabled", "Tags", "Description"]
DISKS_HEADER = ["VM ID", "VM Name", "Node", "Interface", "Kind", "Raw",
                "Datastore", "Volume", "Size GB", "Size Raw", "File Format"]


def write_csv(path, header, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=header)
        writer.writeheader()
        writer.writerows(rows)


class TestSheet(unittest.TestCase):
    def test_header_is_28_sheet_columns_in_order(self):
        self.assertEqual(len(sheet.SHEET_COLUMNS), 28)
        self.assertEqual(sheet.SHEET_COLUMNS[0], "S. N")
        self.assertEqual(sheet.SHEET_COLUMNS[-1], "Remarks")
        self.assertIn("VM Costing", sheet.SHEET_COLUMNS)
        self.assertIn("Storage %", sheet.SHEET_COLUMNS)

    def test_vm109_row_from_synthetic_fetch_output(self):
        with tempfile.TemporaryDirectory() as tmp:
            fetch_path = os.path.join(tmp, "vms.csv")
            disks_path = os.path.join(tmp, "disks.csv")
            out_path = os.path.join(tmp, "sheet.csv")
            write_csv(fetch_path, FETCH_HEADER, [{
                "VM ID": "109", "VM Name": "p-as-ap-bpp-bpip-8-3", "Node": "op-srv-01",
                "Status": "running", "Template": "", "CPU": "8", "Sockets": "1",
                "RAM MB": "16384", "RAM GB": "16.0", "Data Disks": "1",
                "OS Type": "l26", "Machine": "", "BIOS": "", "Boot Order": "scsi0;ide2;net0",
                "Agent Enabled": "True",
                "Tags": "0;18-11-26;192.168.8.3;bpprod;buildpiper;hoop;siddharth-gupta-opstree;ubuntu-24",
                "Description": "",
            }, {
                "VM ID": "103", "VM Name": "coe-golden-image", "Node": "op-srv-01",
                "Status": "running", "Template": "True", "CPU": "2", "Sockets": "1",
                "RAM MB": "2048", "RAM GB": "2.0", "Data Disks": "1",
                "OS Type": "other", "Machine": "", "BIOS": "", "Boot Order": "",
                "Agent Enabled": "",
                "Tags": "",
                "Description": "",
            }])
            write_csv(disks_path, DISKS_HEADER, [{
                "VM ID": "109", "VM Name": "p-as-ap-bpp-bpip-8-3", "Node": "op-srv-01",
                "Interface": "scsi0", "Kind": "data", "Raw": "local:109/vm-109-disk-0.qcow2,size=200G",
                "Datastore": "local", "Volume": "109/vm-109-disk-0.qcow2", "Size GB": "200.0",
                "Size Raw": "200G", "File Format": "qcow2",
            }, {
                "VM ID": "109", "VM Name": "p-as-ap-bpp-bpip-8-3", "Node": "op-srv-01",
                "Interface": "ide2", "Kind": "cloud-init", "Raw": "local:109/vm-109-cloudinit,media=cdrom",
                "Datastore": "local", "Volume": "109/vm-109-cloudinit", "Size GB": "0.00390625",
                "Size Raw": "4M", "File Format": "",
            }, {
                "VM ID": "103", "VM Name": "coe-golden-image", "Node": "op-srv-01",
                "Interface": "scsi0", "Kind": "data", "Raw": "local:103/vm-103-disk-0,size=60G",
                "Datastore": "local", "Volume": "103/vm-103-disk-0", "Size GB": "60.0",
                "Size Raw": "60G", "File Format": "",
            }])
            code = sheet.main(["--in", fetch_path, "--disks", disks_path,
                               "--out", out_path, "--date", "2026-12-03"])
            self.assertEqual(code, 0)
            with open(out_path, newline="", encoding="utf-8") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 2)
            by_id = {r["VM ID"]: r for r in rows}
            vm109 = by_id["109"]
            self.assertEqual(vm109["S. N"], "2")
            self.assertEqual(vm109["VM ID"], "109")
            self.assertEqual(vm109["Tool"], "bpip")
            self.assertEqual(vm109["Team"], "bpp")
            self.assertEqual(vm109["IP Address"], "192.168.8.3")
            self.assertEqual(vm109["CPU"], "8")
            self.assertEqual(vm109["RAM GB"], "16.0")
            self.assertEqual(vm109["HDD GB"], "200")
            self.assertEqual(vm109["O.S."], "Ubuntu 24.04")
            self.assertEqual(vm109["Owner"], "Siddharth Gupta")
            self.assertEqual(vm109["Date Created"], "18/11/26")
            self.assertEqual(vm109["Duration"], "15")
            self.assertEqual(vm109["Remarks"], "")
            # Weekly, storage, costing and backup columns stay blank
            self.assertEqual(vm109["CPU Last Week %"], "")
            self.assertEqual(vm109["Storage %"], "")
            self.assertEqual(vm109["VM Costing"], "")
            self.assertEqual(vm109["Backup Status"], "")
            # Cloud-init disk is not counted in HDD GB, only the data disk is
            vm103 = by_id["103"]
            self.assertEqual(vm103["S. N"], "1")
            self.assertEqual(vm103["HDD GB"], "60")
            self.assertEqual(vm103["Remarks"], "template")
            self.assertEqual(vm103["Owner"], "")
            self.assertEqual(vm103["Date Created"], "")


if __name__ == "__main__":
    unittest.main()
