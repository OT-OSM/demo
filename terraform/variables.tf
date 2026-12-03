variable "proxmox_endpoint" {
  description = "Proxmox API endpoint, e.g. https://192.168.10.211:8006/api2/json. Set via TF_VAR_proxmox_endpoint or GitHub Secret PROXMOX_ENDPOINT."
  type        = string
  sensitive   = true
}

variable "proxmox_api_token" {
  description = "Proxmox API token in user@realm!token-id=secret format. Set via TF_VAR_proxmox_api_token or GitHub Secret PROXMOX_API_TOKEN. Never put it in code."
  type        = string
  sensitive   = true
}

variable "vms" {
  description = "Map of VMs to import, keyed by VM ID. All 62 Ashwathama VMs, from vms.auto.tfvars as pasted by Vishal on 2026-12-03. v1 schema: one disk, one NIC, cpu, memory_mb, datastore_id, bridge, tags, ostype, machine."
  type = map(object({
    name                   = string
    node                   = string
    description            = optional(string)
    hotplug                = optional(string)
    cpu_affinity           = optional(string)
    initialization_upgrade = optional(bool)
    cpu                    = number
    memory_mb              = number
    disk_gb                = number
    datastore_id           = string
    bridge                 = string
    tags                   = list(string)
    ostype                 = optional(string, "")
    machine                = optional(string, "")
    cpu_type               = optional(string)
    scsi_hardware          = optional(string)
    on_boot                = optional(bool)
    started                = optional(bool)
    file_format            = optional(string)
    iothread               = optional(bool)
    replicate              = optional(bool)
    firewall               = optional(bool)
    cdrom_file_id          = optional(string)
    cdrom_interface        = optional(string)
    cpu_numa               = optional(bool)
    cpu_hotplugged         = optional(number)
    nic_queues             = optional(number)
  }))
}
