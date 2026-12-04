# One VM or template. Every value comes from fetch.py, per VM.
# Null means unknown, the argument is omitted, never guessed.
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
  bios          = var.bios
  template      = var.template

  cpu {
    cores      = var.cpu_cores
    type       = var.cpu_type
    numa       = var.cpu_numa
    hotplugged = var.cpu_hotplugged
    affinity   = var.cpu_affinity
  }

  # VM 100 only: memory_ignore omits this block, live RAM stays untouched.
  dynamic "memory" {
    for_each = var.memory_ignore == true ? [] : [1]
    content {
      dedicated = var.memory_mb
    }
  }

  # One disk block per live data disk. Never omit a live disk.
  dynamic "disk" {
    for_each = var.disks
    content {
      datastore_id = disk.value.datastore_id
      interface    = disk.value.interface
      size         = disk.value.size_gb
      file_format  = disk.value.file_format
      iothread     = disk.value.iothread
      backup       = disk.value.backup
      replicate    = disk.value.replicate
    }
  }

  network_device {
    bridge   = var.bridge
    model    = "virtio"
    firewall = var.firewall
    queues   = var.nic_queues
  }

  # CDROM only when live config has one. file_id "none" is a real value.
  dynamic "cdrom" {
    for_each = var.cdrom_file_id != null && var.cdrom_file_id != "" ? [1] : []
    content {
      file_id   = var.cdrom_file_id
      interface = var.cdrom_interface != null ? var.cdrom_interface : "ide2"
    }
  }

  # Initialization is not declared: declaring it made the provider
  # default datastore_id to local-lvm, which is not live (VM 149).
  lifecycle {
    ignore_changes = [initialization]
  }

  # Agent block only when live agent is on.
  dynamic "agent" {
    for_each = var.agent_enabled == true ? [1] : []
    content {
      enabled = true
      timeout = "15m"
      trim    = false
      type    = "virtio"
    }
  }

  operating_system {
    type = var.ostype
  }

  machine = var.machine != "" ? var.machine : null

  tags = var.tags
}
