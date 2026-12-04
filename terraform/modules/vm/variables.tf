variable "template" {
  description = "True for a template, false for a running VM."
  type        = bool
  default     = false
}

variable "vm_id" {
  type = number
}

variable "node_name" {
  type = string
}

variable "name" {
  type = string
}

variable "description" {
  description = "Description from live /config. Null means none."
  type        = string
  default     = null
}

variable "hotplug" {
  description = "Hotplug from live /config. Null means none."
  type        = string
  default     = null
}

variable "cpu_affinity" {
  description = "CPU affinity from live /config, e.g. 0,1. Null means none."
  type        = string
  default     = null
}

variable "initialization_upgrade" {
  description = "Audit only, not used by the module. See main.tf."
  type        = bool
  default     = null
}

variable "cpu_cores" {
  type = number
}

variable "cpu_type" {
  description = "CPU type from live /config, e.g. host. Null means unknown, never guessed."
  type        = string
  default     = null
}

variable "scsi_hardware" {
  description = "SCSI hardware from live /config, e.g. virtio-scsi-single."
  type        = string
  default     = null
}

variable "on_boot" {
  description = "On-boot from live /config. Missing key means false."
  type        = bool
  default     = null
}

variable "cpu_numa" {
  description = "NUMA from live /config. Missing key means false."
  type        = bool
  default     = null
}

variable "cpu_hotplugged" {
  description = "Hotplugged vCPUs, from /config vcpus."
  type        = number
  default     = null
}

variable "nic_queues" {
  description = "NIC queues from live /config net0. Null means unknown."
  type        = number
  default     = null
}

variable "started" {
  description = "Running is true, stopped is false, from live status."
  type        = bool
  default     = null
}

variable "memory_mb" {
  type = number
}

variable "memory_ignore" {
  description = "Omit the memory block. True only for VM 100, see fetch.py."
  type        = bool
  default     = false
}

variable "disks" {
  description = "Every live data disk, one entry per disk. Never omit one."
  type = list(object({
    interface    = string
    datastore_id = optional(string)
    size_gb      = optional(number)
    file_format  = optional(string)
    iothread     = optional(bool)
    backup       = optional(bool)
    replicate    = optional(bool)
  }))
  default = []
}

variable "bios" {
  description = "BIOS from live /config, e.g. seabios or ovmf. Null means none."
  type        = string
  default     = null
}

variable "agent_enabled" {
  description = "QEMU agent from live /config. Null or false omits the block."
  type        = bool
  default     = null
}

variable "bridge" {
  description = "Bridge from live config, e.g. vmbr0."
  type        = string
}

variable "firewall" {
  description = "NIC firewall from live /config. Null means unknown."
  type        = bool
  default     = null
}

variable "cdrom_file_id" {
  description = "CDROM file_id from live /config, or none. Null means no CDROM."
  type        = string
  default     = null
}

variable "cdrom_interface" {
  description = "CDROM interface from live /config, e.g. ide2."
  type        = string
  default     = null
}

variable "tags" {
  type    = list(string)
  default = []
}

variable "ostype" {
  description = "OS type from live config, e.g. l26."
  type        = string
}

variable "machine" {
  description = "Machine type from live config, e.g. q35. Empty means not set."
  type        = string
  default     = ""
}

