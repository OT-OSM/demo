#!/usr/bin/env python3
"""Offline tests for fetch.py v3.2, clean rebuild. No network, no Proxmox, no credentials.

Run: python3 -m unittest discover -s tests -v
Covers: multiple disks and NICs, CD-ROM exclusion, fractional and T sizes,
missing values, failed requests, templates, HCL escaping, partial runs,
reconciliation inventory, and v1 tfvars output.
"""
import json
import os
import sys
import tempfile
import unittest
from unittest import mock

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import fetch


class FakeResponse:
    def __init__(self, status_code, data):
        self.status_code = status_code
        self._data = data

    def json(self):
        return {"data": self._data}

    def raise_for_status(self):
        if self.status_code >= 400:
            raise Exception(f"HTTP {self.status_code}")


class FakeSession:
    def __init__(self, listings, configs, statuses=None):
        self.listings = listings
        self.configs = configs
        self.statuses = statuses or {}
        self.headers = {}
        self.verify = False
        self.calls = []

    def get(self, url, timeout=30):
        self.calls.append(url)
        if url.endswith("/qemu"):
            return FakeResponse(200, self.listings)
        if "/status/current" in url:
            vmid = int(url.split("/")[-3])
            if vmid in self.statuses:
                return FakeResponse(self.statuses[vmid][0], self.statuses[vmid][1])
            return FakeResponse(200, {"status": "running"})
        vmid = int(url.split("/")[-2])
        if vmid in self.configs:
            status, data = self.configs[vmid]
            return FakeResponse(status, data)
        return FakeResponse(404, {})


def run_fetch(session, tmp):
    with mock.patch.object(fetch.requests, "Session", return_value=session):
        with mock.patch.dict(os.environ, {"PVE_TOKEN_ASHWATHAMA": "vishal@pam!test=SECRET123"}):
            return fetch.main([
                "--host", "ashwathama.opstree.net", "--node", "op-srv-01",
                "--out", os.path.join(tmp, "vms.csv"),
                "--disks-out", os.path.join(tmp, "disks.csv"),
                "--nics-out", os.path.join(tmp, "nics.csv"),
                "--tfvars", os.path.join(tmp, "vms.auto.tfvars"),
                "--tfvars-v1", os.path.join(tmp, "vms-v1.auto.tfvars"),
                "--tfvars-v1plus", os.path.join(tmp, "vms-v1plus.auto.tfvars"),
                "--inventory-out", os.path.join(tmp, "inventory.csv"),
                "--summary-out", os.path.join(tmp, "summary.json"),
            ])


VM109_CONFIG = {
    "name": "p-as-ap-bpp-bpip-8-3", "cores": 8, "sockets": 1, "memory": 16384,
    "ostype": "l26", "machine": "", "bios": "", "boot": "order=scsi0;ide2;net0",
    "agent": "1", "cpu": "host", "scsihw": "virtio-scsi-single", "onboot": 1,
    "scsi0": "local:109/vm-109-disk-0.qcow2,iothread=1,size=200G",
    "ide2": "local:109/vm-109-cloudinit,media=cdrom,size=4M",
    "net0": "virtio=BC:24:11:AA:BB:CC,bridge=vmbr0,firewall=1",
    "tags": "x",
}


class TestParseSize(unittest.TestCase):
    def test_fractional_g(self):
        self.assertEqual(fetch.parse_size_gb("1.5G"), 1.5)

    def test_t_size(self):
        self.assertEqual(fetch.parse_size_gb("1T"), 1024.0)
        self.assertEqual(fetch.parse_size_gb("2.5T"), 2560.0)

    def test_m_and_k(self):
        self.assertEqual(fetch.parse_size_gb("512M"), 0.5)
        self.assertAlmostEqual(fetch.parse_size_gb("1024K"), 0.0009765625)

    def test_missing_and_bad(self):
        self.assertIsNone(fetch.parse_size_gb(None))
        self.assertIsNone(fetch.parse_size_gb(""))
        self.assertIsNone(fetch.parse_size_gb("banana"))
        self.assertIsNone(fetch.parse_size_gb("200"))  # no unit in Proxmox size=, kept as None, not guessed


class TestDevices(unittest.TestCase):
    def test_multiple_disks_and_nics(self):
        cfg = dict(VM109_CONFIG)
        cfg["scsi2"] = "local:109/vm-109-disk-1.qcow2,size=50G"
        cfg["net1"] = "e1000=BC:24:11:AA:BB:DD,bridge=vmbr1"
        disks = [fetch.parse_disk_device(k, cfg[k]) for k in sorted(cfg) if fetch.DISK_KEYS.match(k)]
        self.assertEqual([d["interface"] for d in disks], ["ide2", "scsi0", "scsi2"])
        self.assertEqual([d["kind"] for d in disks], ["cloud-init", "data", "data"])
        self.assertEqual([d["interface"] for d in disks if d["kind"] == "data"], ["scsi0", "scsi2"])
        nics = [fetch.parse_nic_device(k, cfg[k]) for k in sorted(cfg) if fetch.NIC_KEYS.match(k)]
        self.assertEqual([n["interface"] for n in nics], ["net0", "net1"])
        self.assertEqual(nics[1]["bridge"], "vmbr1")

    def test_scsi2_only_disk_is_not_missed(self):
        cfg = {"scsi2": "local:200/vm-200-disk-0.qcow2,size=32G"}
        disks = [fetch.parse_disk_device(k, cfg[k]) for k in sorted(cfg) if fetch.DISK_KEYS.match(k)]
        self.assertEqual(len(disks), 1)
        self.assertEqual(disks[0]["interface"], "scsi2")
        self.assertEqual(disks[0]["size_gb"], 32.0)

    def test_cdrom_and_cloudinit_excluded_from_data(self):
        self.assertEqual(fetch.classify_disk("ide0", "none,media=cdrom"), "cdrom")
        self.assertEqual(fetch.classify_disk("ide2", "local:109/vm-109-cloudinit,media=cdrom,size=4M"), "cloud-init")
        self.assertEqual(fetch.classify_disk("scsi0", "local:109/vm-109-disk-0.qcow2,size=200G"), "data")
        self.assertEqual(fetch.classify_disk("efidisk0", "local-lvm:vm-109-disk-0,efitype=4m,size=4M"), "efi-disk")

    def test_missing_values_distinguishable(self):
        self.assertIsNone(fetch.parse_int_or_none(None))
        self.assertIsNone(fetch.parse_int_or_none(""))
        self.assertIsNone(fetch.parse_size_gb(None))
        self.assertIsNone(fetch.parse_agent(None))
        self.assertIsNone(fetch.parse_boot_order(None))
        self.assertIsNone(fetch.parse_boot_order(""))
        self.assertEqual(fetch.parse_boot_order("order=scsi0;ide2;net0"), ["scsi0", "ide2", "net0"])


class TestHclEscaping(unittest.TestCase):
    def test_quote_backslash_newline(self):
        self.assertEqual(fetch.hcl_str('a"b\\c\nd'), json.dumps('a"b\\c\nd', ensure_ascii=False))
        self.assertIn('\\"', fetch.hcl_str('a"b'))
        self.assertIn('\\\\', fetch.hcl_str('a\\b'))
        # Dollar and backtick are not special in json.dumps, they stay literal
        self.assertEqual(fetch.hcl_str("${var.x}"), '"${var.x}"')


class TestRun(unittest.TestCase):
    def test_vm109_full_run(self):
        with tempfile.TemporaryDirectory() as tmp:
            session = FakeSession(
                [{"vmid": 109, "name": "p-as-ap-bpp-bpip-8-3", "status": "running",
                  "tags": "0;18-11-26;192.168.8.3;bpprod;buildpiper;hoop;siddharth-gupta-opstree;ubuntu-24"}],
                {109: (200, VM109_CONFIG)},
            )
            code = run_fetch(session, tmp)
            self.assertEqual(code, 0)
            summary = json.load(open(os.path.join(tmp, "summary.json")))
            self.assertEqual((summary["requested"], summary["fetched"]), (1, 1))
            self.assertEqual(summary["failed"], [])
            self.assertFalse(summary["partial"])
            tfvars = open(os.path.join(tmp, "vms.auto.tfvars")).read()
            self.assertIn('"109"', tfvars)
            self.assertIn('file_format = "qcow2"', tfvars)
            self.assertIn("iothread = true", tfvars)
            self.assertIn('firewall = true', tfvars)
            self.assertIn('boot_order = ["scsi0", "ide2", "net0"]', tfvars)
            self.assertIn("sockets = 1", tfvars)
            # No GET other than list/config/status, and no token in outputs
            self.assertTrue(all("/qemu" in c for c in session.calls))
            for path in ("vms.csv", "disks.csv", "nics.csv", "vms.auto.tfvars", "vms-v1.auto.tfvars", "inventory.csv", "summary.json"):
                self.assertNotIn("SECRET123", open(os.path.join(tmp, path)).read())

    def test_template_excluded_and_counted(self):
        with tempfile.TemporaryDirectory() as tmp:
            session = FakeSession(
                [{"vmid": 9000, "name": "ubuntu-template", "template": 1, "tags": ""}],
                {9000: (200, {"name": "ubuntu-template", "cores": 2, "memory": 2048, "template": 1,
                              "scsi0": "local-lvm:vm-9000-disk-0,size=20G", "net0": "virtio=AA:BB,bridge=vmbr0"})},
            )
            code = run_fetch(session, tmp)
            self.assertEqual(code, 0)
            summary = json.load(open(os.path.join(tmp, "summary.json")))
            self.assertEqual(summary["templates"], [9000])
            tfvars = open(os.path.join(tmp, "vms.auto.tfvars")).read()
            self.assertNotIn('"9000"', tfvars)

    def test_failed_request_partial_and_preserves_previous(self):
        with tempfile.TemporaryDirectory() as tmp:
            good = os.path.join(tmp, "vms.auto.tfvars")
            open(good, "w").write("PREVIOUS GOOD OUTPUT\n")
            session = FakeSession(
                [{"vmid": 109, "name": "a", "tags": ""}, {"vmid": 110, "name": "b", "tags": ""}],
                {109: (200, VM109_CONFIG), 110: (500, {})},
            )
            code = run_fetch(session, tmp)
            self.assertEqual(code, 1)
            # Previous good tfvars preserved, partial written separately
            self.assertEqual(open(good).read(), "PREVIOUS GOOD OUTPUT\n")
            self.assertTrue(os.path.exists(good + ".PARTIAL"))
            summary = json.load(open(os.path.join(tmp, "summary.json.PARTIAL")))
            self.assertTrue(summary["partial"])
            self.assertEqual(len(summary["failed"]), 1)
            self.assertEqual(summary["failed"][0]["vmid"], 110)

    def test_multiple_data_disks_ambiguous_not_silently_chosen(self):
        with tempfile.TemporaryDirectory() as tmp:
            cfg = dict(VM109_CONFIG)
            cfg["scsi1"] = "local:109/vm-109-disk-1.qcow2,size=10G"
            session = FakeSession(
                [{"vmid": 109, "name": "p-as-ap-bpp-bpip-8-3", "tags": ""}],
                {109: (200, cfg)},
            )
            code = run_fetch(session, tmp)
            self.assertEqual(code, 0)
            summary = json.load(open(os.path.join(tmp, "summary.json")))
            self.assertTrue(any("ambiguous" in e["reason"] for e in summary["excluded"]))
            disks = open(os.path.join(tmp, "disks.csv")).read()
            self.assertIn("scsi0", disks)
            self.assertIn("scsi1", disks)


class TestInventoryAndV1(unittest.TestCase):
    def test_inventory_and_v1_for_vm109(self):
        with tempfile.TemporaryDirectory() as tmp:
            session = FakeSession(
                [{"vmid": 109, "name": "p-as-ap-bpp-bpip-8-3", "status": "running",
                  "tags": "0;18-11-26;192.168.8.3;bpprod;buildpiper;hoop;siddharth-gupta-opstree;ubuntu-24"}],
                {109: (200, VM109_CONFIG)},
            )
            code = run_fetch(session, tmp)
            self.assertEqual(code, 0)
            inventory = open(os.path.join(tmp, "inventory.csv")).read()
            self.assertIn("VM ID,VM Name,Node,Status,Template", inventory)
            self.assertIn("109,p-as-ap-bpp-bpip-8-3,op-srv-01,running,", inventory)
            v1 = open(os.path.join(tmp, "vms-v1.auto.tfvars")).read()
            self.assertIn('"109"', v1)
            self.assertIn("disk_gb = 200", v1)
            self.assertIn('datastore_id = "local"', v1)
            self.assertIn('bridge = "vmbr0"', v1)
            self.assertIn('ostype = "l26"', v1)

    def test_inventory_includes_template_even_when_excluded_from_tfvars(self):
        with tempfile.TemporaryDirectory() as tmp:
            session = FakeSession(
                [{"vmid": 9000, "name": "ubuntu-template", "template": 1, "tags": ""}],
                {9000: (200, {"name": "ubuntu-template", "cores": 2, "memory": 2048, "template": 1,
                              "scsi0": "local-lvm:vm-9000-disk-0,size=20G", "net0": "virtio=AA:BB,bridge=vmbr0"})},
            )
            code = run_fetch(session, tmp)
            self.assertEqual(code, 0)
            inventory = open(os.path.join(tmp, "inventory.csv")).read()
            self.assertIn("9000,ubuntu-template,op-srv-01,running,True", inventory)
            tfvars = open(os.path.join(tmp, "vms.auto.tfvars")).read()
            self.assertNotIn('"9000"', tfvars)
            v1 = open(os.path.join(tmp, "vms-v1.auto.tfvars")).read()
            self.assertNotIn('"9000"', v1)


class TestPerVmFields(unittest.TestCase):
    def test_cpu_type_scsi_onboot_started_cdrom(self):
        cfg = dict(VM109_CONFIG)
        # ide2 in VM109_CONFIG is cloud-init, add a real cdrom on ide0
        cfg["ide0"] = "local:iso/ubuntu-24.04-live-server-amd64.iso,media=cdrom"
        cfg["scsi0"] = "local:109/vm-109-disk-0.qcow2,iothread=1,replicate=1,size=200G,format=qcow2"
        with tempfile.TemporaryDirectory() as tmp:
            session = FakeSession(
                [{"vmid": 109, "name": "p-as-ap-bpp-bpip-8-3", "status": "running", "tags": ""}],
                {109: (200, cfg)},
            )
            code = run_fetch(session, tmp)
            self.assertEqual(code, 0)
            rows = open(os.path.join(tmp, "vms.csv")).read()
            self.assertIn("CPU Type", rows)
            self.assertIn("host", rows)
            self.assertIn("virtio-scsi-single", rows)
            self.assertIn("local:iso/ubuntu-24.04-live-server-amd64.iso", rows)
            v1p = open(os.path.join(tmp, "vms-v1plus.auto.tfvars")).read()
            self.assertIn('cpu_type = "host"', v1p)
            self.assertIn('scsi_hardware = "virtio-scsi-single"', v1p)
            self.assertIn("on_boot = true", v1p)
            self.assertIn("started = true", v1p)
            self.assertIn('file_format = "qcow2"', v1p)
            self.assertIn("replicate = true", v1p)
            self.assertIn("iothread = true", v1p)
            self.assertIn("firewall = true", v1p)
            self.assertIn('cdrom_file_id = "local:iso/ubuntu-24.04-live-server-amd64.iso"', v1p)
            self.assertIn('cdrom_interface = "ide0"', v1p)
            v2 = open(os.path.join(tmp, "vms.auto.tfvars")).read()
            self.assertIn('cpu_type = "host"', v2)
            self.assertIn("replicate = true", v2)

    def test_x86_cpu_and_raw_disk_and_no_cdrom(self):
        cfg = {
            "name": "test-vm", "cores": 2, "sockets": 1, "memory": 2048,
            "ostype": "l26", "cpu": "x86-64-v2-AES", "scsihw": "virtio-scsi-pci",
            "onboot": 0, "agent": "1",
            "scsi0": "local:200/vm-200-disk-0.raw,size=30G",
            "net0": "virtio=BC:24:11:AA:BB:CC,bridge=vmbr0,firewall=0",
        }
        with tempfile.TemporaryDirectory() as tmp:
            session = FakeSession(
                [{"vmid": 200, "name": "test-vm", "status": "stopped", "tags": ""}],
                {200: (200, cfg)},
                statuses={200: (200, {"status": "stopped"})},
            )
            code = run_fetch(session, tmp)
            self.assertEqual(code, 0)
            v1p = open(os.path.join(tmp, "vms-v1plus.auto.tfvars")).read()
            self.assertIn('cpu_type = "x86-64-v2-AES"', v1p)
            self.assertIn('scsi_hardware = "virtio-scsi-pci"', v1p)
            self.assertIn("on_boot = false", v1p)
            self.assertIn("started = false", v1p)
            self.assertIn('file_format = "raw"', v1p)
            self.assertIn("firewall = false", v1p)
            self.assertIn("cdrom_file_id = null", v1p)

    def test_cdrom_none_is_real_value_not_null(self):
        # v5 correction: parse returns "none", and the module now
        # includes a cdrom block for it. Earlier v3/v4 treated
        # "none" as no cdrom, which made the plan remove the live
        # cdrom on VM 151. "none" is a value, null is no cdrom.
        self.assertEqual(fetch.parse_disk_device("ide0", "none,media=cdrom")["file_id"], "none")
        self.assertTrue(fetch.parse_started({"status": "running"}, {}))
        self.assertFalse(fetch.parse_started({"status": "stopped"}, {}))
        self.assertIsNone(fetch.parse_started({}, {}))

    def test_missing_onboot_is_false_not_null(self):
        # v4 fix: a missing onboot key is Proxmox 0, not unknown.
        # Null would let the provider default on_boot to true and
        # the plan would show false -> true for those VMs.
        self.assertFalse(fetch.parse_onboot(None))
        self.assertFalse(fetch.parse_onboot(""))
        self.assertTrue(fetch.parse_onboot(1))
        self.assertFalse(fetch.parse_onboot(0))
        self.assertFalse(fetch.parse_numa(None))
        self.assertFalse(fetch.parse_numa(0))
        self.assertTrue(fetch.parse_numa(1))
        # Started is different: unknown status stays None, it is
        # not a stopped VM, so it must not default to false.
        self.assertIsNone(fetch.parse_started({}, {}))

    def test_numa_hotplugged_and_nic_queues(self):
        # cpu.hotplugged is PVE config vcpus=N, numa is config
        # numa, NIC queues is the net0 queues option.
        self.assertEqual(fetch.parse_hotplugged({"vcpus": 2}), 2)
        self.assertEqual(fetch.parse_hotplugged({}), 0)
        self.assertEqual(fetch.parse_hotplugged(None), 0)
        cfg = {
            "name": "test-vm", "cores": 2, "sockets": 1, "memory": 2048,
            "ostype": "l26", "cpu": "host", "scsihw": "virtio-scsi-single",
            "numa": 1, "vcpus": 2, "agent": "1",
            "scsi0": "local:201/vm-201-disk-0.qcow2,iothread=1,size=30G",
            "net0": "virtio=BC:24:11:AA:BB:CC,bridge=vmbr0,firewall=1,queues=4",
        }
        # No onboot key at all: v4 must write on_boot = false.
        with tempfile.TemporaryDirectory() as tmp:
            session = FakeSession(
                [{"vmid": 201, "name": "test-vm", "status": "running", "tags": ""}],
                {201: (200, cfg)},
            )
            code = run_fetch(session, tmp)
            self.assertEqual(code, 0)
            v1p = open(os.path.join(tmp, "vms-v1plus.auto.tfvars")).read()
            self.assertIn("on_boot = false", v1p)
            self.assertIn("cpu_numa = true", v1p)
            self.assertIn("cpu_hotplugged = 2", v1p)
            self.assertIn("nic_queues = 4", v1p)
            rows = open(os.path.join(tmp, "vms.csv")).read()
            self.assertIn("CPU NUMA", rows)
            self.assertIn("CPU Hotplugged", rows)
            self.assertIn("NIC Queues", rows)


class TestV5FinalThree(unittest.TestCase):
    def test_parse_ciupgrade(self):
        # bpg provider initialization.upgrade maps to PVE ciupgrade.
        self.assertFalse(fetch.parse_ciupgrade(0))
        self.assertFalse(fetch.parse_ciupgrade("0"))
        self.assertTrue(fetch.parse_ciupgrade(1))
        self.assertTrue(fetch.parse_ciupgrade("1"))
        # Missing ciupgrade means no initialization block in live
        # state, not upgrade false, so it stays None.
        self.assertIsNone(fetch.parse_ciupgrade(None))
        self.assertIsNone(fetch.parse_ciupgrade(""))

    def test_vm131_affinity_vm149_description_and_ciupgrade_vm151_cdrom_none(self):
        # One run with all three v5 cases, using the live values
        # from the v4 plan blocks, not invented values.
        configs = {
            131: (200, {
                "name": "p-as-k8-bpp-ctr2-10-10", "cores": 2, "sockets": 1,
                "memory": 6144, "ostype": "l26", "cpu": "host",
                "scsihw": "virtio-scsi-single", "onboot": 1, "numa": 1,
                "vcpus": 2, "affinity": "0,1", "agent": "1",
                "scsi0": "local:131/vm-131-disk-0.raw,iothread=1,size=60G",
                "ide2": "local:iso/ubuntu-24.04-live-server-amd64.iso,media=cdrom",
                "net0": "virtio=BC:24:11:0F:C2:D7,bridge=vmbr0,firewall=0",
            }),
            149: (200, {
                "name": "d-as-ap-coe-hrbr-8-205", "cores": 2, "sockets": 1,
                "memory": 4096, "ostype": "l26", "cpu": "host",
                "scsihw": "virtio-scsi-single", "onboot": 1,
                "description": "Managed by Terraform.",
                "hotplug": "network,disk,usb", "ciupgrade": 0,
                "agent": "1",
                "scsi0": "local:149/vm-149-disk-0.qcow2,iothread=1,size=100G",
                "net0": "virtio=BC:24:11:FD:11:31,bridge=vmbr0,firewall=1",
            }),
            151: (200, {
                "name": "d-as-ap-coe-nbrd-10-93", "cores": 2, "sockets": 1,
                "memory": 4096, "ostype": "l26", "cpu": "x86-64-v2-AES",
                "scsihw": "virtio-scsi-single", "onboot": 1, "agent": "1",
                "scsi0": "local:151/vm-151-disk-0.qcow2,iothread=1,size=30G",
                "ide2": "none,media=cdrom",
                "net0": "virtio=BC:24:11:0C:BF:A0,bridge=vmbr0,firewall=0",
            }),
        }
        listings = [{"vmid": v, "name": c[1]["name"], "status": "running", "tags": ""}
                    for v, c in configs.items()]
        with tempfile.TemporaryDirectory() as tmp:
            session = FakeSession(listings, configs)
            code = run_fetch(session, tmp)
            self.assertEqual(code, 0)
            v1p = open(os.path.join(tmp, "vms-v1plus.auto.tfvars")).read()
            # VM 131: cpu affinity is a real live value, not null.
            self.assertIn('cpu_affinity = "0,1"', v1p)
            # VM 149: description and initialization upgrade false.
            self.assertIn('description = "Managed by Terraform."', v1p)
            self.assertIn('hotplug = "network,disk,usb"', v1p)
            self.assertIn("initialization_upgrade = false", v1p)
            # VM 151: cdrom file_id "none" is a real live value,
            # it must be written as "none", never as null.
            self.assertIn('cdrom_file_id = "none"', v1p)
            self.assertIn('cdrom_interface = "ide2"', v1p)
            # The v2 tfvars carries the same fields.
            v2 = open(os.path.join(tmp, "vms.auto.tfvars")).read()
            self.assertIn('cpu_affinity = "0,1"', v2)
            self.assertIn('description = "Managed by Terraform."', v2)
            self.assertIn("initialization_upgrade = false", v2)
            self.assertIn('cdrom_file_id = "none"', v2)

    def test_no_ciupgrade_no_description_no_affinity_means_null(self):
        # A plain VM with none of the v5 keys set must write null
        # for all four, so the module omits them and the provider
        # defaults apply, instead of inventing a value.
        cfg = dict(VM109_CONFIG)
        with tempfile.TemporaryDirectory() as tmp:
            session = FakeSession(
                [{"vmid": 109, "name": "p-as-ap-bpp-bpip-8-3", "status": "running", "tags": ""}],
                {109: (200, cfg)},
            )
            code = run_fetch(session, tmp)
            self.assertEqual(code, 0)
            v1p = open(os.path.join(tmp, "vms-v1plus.auto.tfvars")).read()
            self.assertIn("initialization_upgrade = null", v1p)
            self.assertIn("description = null", v1p)
            self.assertIn("cpu_affinity = null", v1p)
            self.assertIn("hotplug = null", v1p)


if __name__ == "__main__":
    unittest.main()
