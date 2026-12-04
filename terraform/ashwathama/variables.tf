variable "proxmox_endpoint" {
  description = "Proxmox API endpoint, e.g. https://192.168.10.211:8006/api2/json. Set by TF_VAR_proxmox_endpoint."
  type        = string
  sensitive   = true
}

variable "proxmox_api_token" {
  description = "Proxmox API token, user@realm!token-id=secret format. Set by TF_VAR_proxmox_api_token. Never put it in code."
  type        = string
  sensitive   = true
}

variable "vms" {
  description = "VMs to import, keyed by VM ID. From vms.auto.tfvars, made by fetch.py."
  type = map(object({
    name                   = string
    node                   = string
    description            = optional(string)
    hotplug                = optional(string)
    cpu_affinity           = optional(string)
    initialization_upgrade = optional(bool)
    cpu                    = number
    memory_mb              = number
    memory_ignore          = optional(bool)
    disks = list(object({
      interface    = string
      datastore_id = optional(string)
      size_gb      = optional(number)
      file_format  = optional(string)
      iothread     = optional(bool)
      backup       = optional(bool)
      replicate    = optional(bool)
    }))
    bios            = optional(string)
    agent_enabled   = optional(bool)
    bridge          = string
    tags            = list(string)
    ostype          = optional(string, "")
    machine         = optional(string, "")
    cpu_type        = optional(string)
    scsi_hardware   = optional(string)
    on_boot         = optional(bool)
    started         = optional(bool)
    firewall        = optional(bool)
    cdrom_file_id   = optional(string)
    cdrom_interface = optional(string)
    cpu_numa        = optional(bool)
    cpu_hotplugged  = optional(number)
    nic_queues      = optional(number)
  }))
}

variable "templates" {
  description = "Templates to import, keyed by VM ID. Same fields as VMs, template = true in the module."
  type = map(object({
    name                   = string
    node                   = string
    description            = optional(string)
    hotplug                = optional(string)
    cpu_affinity           = optional(string)
    initialization_upgrade = optional(bool)
    cpu                    = number
    memory_mb              = number
    memory_ignore          = optional(bool)
    disks = list(object({
      interface    = string
      datastore_id = optional(string)
      size_gb      = optional(number)
      file_format  = optional(string)
      iothread     = optional(bool)
      backup       = optional(bool)
      replicate    = optional(bool)
    }))
    bios            = optional(string)
    agent_enabled   = optional(bool)
    bridge          = string
    tags            = list(string)
    ostype          = optional(string, "")
    machine         = optional(string, "")
    cpu_type        = optional(string)
    scsi_hardware   = optional(string)
    on_boot         = optional(bool)
    started         = optional(bool)
    firewall        = optional(bool)
    cdrom_file_id   = optional(string)
    cdrom_interface = optional(string)
    cpu_numa        = optional(bool)
    cpu_hotplugged  = optional(number)
    nic_queues      = optional(number)
  }))
  default = {}
}

