# Clean rebuild v6, 2026-12-03. Per-VM values only, no module defaults.
# v6, final 1 VM from the v5 plan: 149 initialization.
# v5: 131 cpu affinity "0,1", 149 description "Managed by
# Terraform." and initialization upgrade false, 151 cdrom
# file_id "none".
# v4: on_boot is always a bool from fetch, missing onboot means False.
# cpu numa, cpu hotplugged (config vcpus) and NIC queues are per-VM.
# v2 guessed host, firewall true, qcow2, virtio-scsi-single and the
# ubuntu24 cdrom for ALL VMs. The v2 plan showed 18 VMs differing
# from those guesses, so v2 defaults are removed here. Every field
# below comes from var.*, which comes from the v1-plus tfvars file,
# which comes from a live fetch.py v3.1 run. Null means unknown,
# the argument is omitted and the provider default applies, and
# that is visible in plan, not hidden by a guessed default.
terraform {
  required_providers {
    proxmox = {
      source  = "bpg/proxmox"
      version = "~> 0.81"
    }
  }
}

resource "proxmox_virtual_environment_vm" "this" {
  node_name = var.node_name
  vm_id     = var.vm_id
  name      = var.name

  description   = var.description
  hotplug       = var.hotplug
  scsi_hardware = var.scsi_hardware
  on_boot       = var.on_boot
  started       = var.started

  cpu {
    cores      = var.cpu_cores
    type       = var.cpu_type
    numa       = var.cpu_numa
    hotplugged = var.cpu_hotplugged
    affinity   = var.cpu_affinity
  }

  memory {
    dedicated = var.memory_mb
  }

  disk {
    datastore_id = var.datastore_id
    interface    = "scsi0"
    size         = var.disk_gb
    file_format  = var.file_format
    iothread     = var.iothread
    replicate    = var.replicate
  }

  network_device {
    bridge   = var.bridge
    model    = "virtio"
    firewall = var.firewall
    queues   = var.nic_queues
  }

  # CDROM when the live config has one. file_id "none" is a real
  # live value, not null: VM 151 live cdrom is file_id "none" on
  # ide2, and omitting the block made the v4 plan remove it.
  # Null or empty means no cdrom in live config, omit the block.
  # cdrom "enabled" is deprecated in bpg/proxmox 0.125 and is
  # not set, file_id decides what is in the drive.
  dynamic "cdrom" {
    for_each = var.cdrom_file_id != null && var.cdrom_file_id != "" ? [1] : []
    content {
      file_id   = var.cdrom_file_id
      interface = var.cdrom_interface != null ? var.cdrom_interface : "ide2"
    }
  }

  # Initialization is NOT declared here, on purpose. VM 149
  # live has an initialization block with upgrade false and
  # all other fields null. Declaring the block in v5 made
  # the provider default datastore_id to "local-lvm", which
  # is not live, so the v5 plan wanted to add datastore_id
  # local-lvm to VM 149. Upstream later removed
  # initialization.upgrade because it cannot be reliably
  # set (bpg commit 2b7dd08, "Can't be reliably set, it is
  # TRUE by default in PVE"). So the block is ignored
  # instead of declared. With a 0-change plan, apply makes
  # no VM change and never touches initialization.
  # initialization_upgrade is still captured by fetch.py
  # into the CSV and the v1plus tfvars, for audit only.
  # It is passed through as a variable but is intentionally
  # not used by this module. Do not re-add an
  # initialization block without re-checking the plan for
  # VM 149 first.
  lifecycle {
    ignore_changes = [initialization]
  }

  agent {
    enabled = true
  }

  operating_system {
    type = var.ostype
  }

  machine = var.machine != "" ? var.machine : null

  tags = var.tags
}
