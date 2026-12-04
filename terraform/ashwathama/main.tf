# Ashwathama: 192.168.10.211, node op-srv-01. 55 VMs + 4 templates.
# Import only. Plan previews, apply writes state. No apply in CI.
terraform {
  required_version = ">= 1.9.0"

  required_providers {
    proxmox = {
      source  = "bpg/proxmox"
      version = "~> 0.81"
    }
  }
}

# TLS check is off, Proxmox uses a self-signed cert.
provider "proxmox" {
  endpoint  = var.proxmox_endpoint
  api_token = var.proxmox_api_token
  insecure  = true
}

# Import each VM by node/VM ID, e.g. op-srv-01/109.
import {
  for_each = var.vms
  to       = module.vm[each.key].proxmox_virtual_environment_vm.this
  id       = "${each.value.node}/${each.key}"
}

# Import each template the same way, into module.template.
import {
  for_each = var.templates
  to       = module.template[each.key].proxmox_virtual_environment_vm.this
  id       = "${each.value.node}/${each.key}"
}

# One module call, looped over all VMs in var.vms.
module "vm" {
  source   = "../modules/vm"
  for_each = var.vms

  vm_id                  = tonumber(each.key)
  node_name              = each.value.node
  name                   = each.value.name
  template               = false
  description            = lookup(each.value, "description", null)
  hotplug                = lookup(each.value, "hotplug", null)
  cpu_cores              = each.value.cpu
  memory_mb              = each.value.memory_mb
  memory_ignore          = lookup(each.value, "memory_ignore", false)
  disks                  = each.value.disks
  bios                   = lookup(each.value, "bios", null)
  agent_enabled          = lookup(each.value, "agent_enabled", null)
  bridge                 = each.value.bridge
  tags                   = each.value.tags
  ostype                 = lookup(each.value, "ostype", "")
  machine                = lookup(each.value, "machine", "")
  cpu_type               = lookup(each.value, "cpu_type", null)
  scsi_hardware          = lookup(each.value, "scsi_hardware", null)
  on_boot                = lookup(each.value, "on_boot", null)
  started                = lookup(each.value, "started", null)
  firewall               = lookup(each.value, "firewall", null)
  cdrom_file_id          = lookup(each.value, "cdrom_file_id", null)
  cdrom_interface        = lookup(each.value, "cdrom_interface", null)
  cpu_numa               = lookup(each.value, "cpu_numa", null)
  cpu_hotplugged         = lookup(each.value, "cpu_hotplugged", null)
  nic_queues             = lookup(each.value, "nic_queues", null)
  cpu_affinity           = lookup(each.value, "cpu_affinity", null)
  initialization_upgrade = lookup(each.value, "initialization_upgrade", null)
}

# Same module, looped over templates, template = true.
module "template" {
  source   = "../modules/vm"
  for_each = var.templates

  vm_id                  = tonumber(each.key)
  node_name              = each.value.node
  name                   = each.value.name
  template               = true
  description            = lookup(each.value, "description", null)
  hotplug                = lookup(each.value, "hotplug", null)
  cpu_cores              = each.value.cpu
  memory_mb              = each.value.memory_mb
  memory_ignore          = lookup(each.value, "memory_ignore", false)
  disks                  = each.value.disks
  bios                   = lookup(each.value, "bios", null)
  agent_enabled          = lookup(each.value, "agent_enabled", null)
  bridge                 = each.value.bridge
  tags                   = each.value.tags
  ostype                 = lookup(each.value, "ostype", "")
  machine                = lookup(each.value, "machine", "")
  cpu_type               = lookup(each.value, "cpu_type", null)
  scsi_hardware          = lookup(each.value, "scsi_hardware", null)
  on_boot                = lookup(each.value, "on_boot", null)
  started                = lookup(each.value, "started", null)
  firewall               = lookup(each.value, "firewall", null)
  cdrom_file_id          = lookup(each.value, "cdrom_file_id", null)
  cdrom_interface        = lookup(each.value, "cdrom_interface", null)
  cpu_numa               = lookup(each.value, "cpu_numa", null)
  cpu_hotplugged         = lookup(each.value, "cpu_hotplugged", null)
  nic_queues             = lookup(each.value, "nic_queues", null)
  cpu_affinity           = lookup(each.value, "cpu_affinity", null)
  initialization_upgrade = lookup(each.value, "initialization_upgrade", null)
}
