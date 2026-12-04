variable "template" {
  description = "True when this entry is a Proxmox template, from the templates map, not a running VM. The module then sets template = true. on_boot and started come from the live fetch per template, same as for VMs: v12 forced both false for templates, and the v12 plan showed on_boot true -> false for templates 101, 125 and 127, whose live onboot is set. A template with on_boot true does not start, template = true stops Proxmox starting it, and live started is false for all 7 templates. False means a regular VM. fetch.py writes templates into the separate templates map, never into the vms map, so a template is never managed as a regular VM."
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
  description = "Proxmox description from live /config, e.g. VM 149 live Managed by Terraform. Null means no description in config, omit it."
  type        = string
  default     = null
}

variable "hotplug" {
  description = "Proxmox hotplug from live /config, e.g. VM 149 live network,disk,usb. Null means unknown, omit it, the provider keeps the live value because hotplug is optional and computed."
  type        = string
  default     = null
}

variable "cpu_affinity" {
  description = "Proxmox cpu affinity from live /config key affinity, e.g. VM 131 live 0,1. Null means no affinity in config, omit it."
  type        = string
  default     = null
}

variable "initialization_upgrade" {
  description = "AUDIT ONLY, intentionally not used by the module in v6. Proxmox ciupgrade from live /config, 0 is false, 1 is true, missing is null, e.g. VM 149 live false. fetch.py still captures it into the CSV and the v1plus tfvars, so the live value is on record. The module does NOT declare an initialization block: declaring it in v5 made the provider default datastore_id to local-lvm, which is not live, and the v5 plan wanted to add it to VM 149. Initialization is ignored via lifecycle ignore_changes in main.tf instead."
  type        = bool
  default     = null
}

variable "cpu_cores" {
  type = number
}

variable "cpu_type" {
  description = "Proxmox cpu type from live /config, e.g. host or x86-64-v2-AES. Null means unknown, omit it, never guess host."
  type        = string
  default     = null
}

variable "scsi_hardware" {
  description = "Proxmox scsihw from live /config, e.g. virtio-scsi-single. Null means unknown, omit it."
  type        = string
  default     = null
}

variable "on_boot" {
  description = "Proxmox onboot from live /config, 1 is true, 0 is false, missing key is false, not null. fetch.py always writes a bool now, so the provider true default can never turn a missing onboot into true."
  type        = bool
  default     = null
}

variable "cpu_numa" {
  description = "Proxmox numa from live /config, 1 is true, 0 is false, missing key is false. Provider default is false, so null also means false."
  type        = bool
  default     = null
}

variable "cpu_hotplugged" {
  description = "Number of hotplugged vCPUs, from Proxmox /config key vcpus (bpg provider cpu.hotplugged is PVE vcpus=N). Missing vcpus means 0, the provider default."
  type        = number
  default     = null
}

variable "nic_queues" {
  description = "Network device queues from live /config net0 queues option, per VM. Null means unknown, omit it."
  type        = number
  default     = null
}

variable "started" {
  description = "VM status from live /status/current, running is true, stopped is false. Null means unknown, omit it."
  type        = bool
  default     = null
}

variable "memory_mb" {
  type = number
}

variable "memory_ignore" {
  description = "Omit the memory block in Terraform, VM 100 only, from fetch.py 3.7. v11: the v10 plan showed, on VM 100 only, a + memory block, dedicated 512, even though live /config has only memory 512 and agent 1, no balloon key, no bios key, no machine key. The provider import did not populate the memory block in state for this VM. True means the dynamic memory block is omitted and live RAM 512 stays untouched. False or null means the block is declared exactly as before, dedicated = memory_mb, so RAM drift is still visible in plan. fetch.py writes true only for VM 100, false for every other VM. To change VM 100 RAM later, remove VM 100 from MEMORY_IGNORE_VM_IDS in fetch.py first. Do NOT set this true for any other VM."
  type        = bool
  default     = false
}

variable "disks" {
  description = "Every data disk from live /config, one entry per disk, from fetch.py 3.6. Backup is per disk: backup=0 is false, backup=1 is true, missing is null, never guessed. VM 100 scsi1 live is backup false, scsi0 has no backup key. Single-disk VMs have one entry. VM 100 has scsi0 30 GB and scsi1 700 GB, VM 118 has scsi0, scsi1 and scsi2, VM 146 and 160 have scsi0 and scsi1. v8 kept only scsi0, so its plan wanted to delete the other disks. Never omit a live disk here."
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
  description = "Proxmox bios from live /config, e.g. seabios or ovmf, per VM, from fetch.py 3.5. VM 118 live is ovmf. Null means no bios key in config, omit it, never guess seabios."
  type        = string
  default     = null
}

variable "agent_enabled" {
  description = "QEMU agent from live /config key agent, per VM, from fetch.py 3.6. 1 or enabled=1 is true, 0 or enabled=0 is false, missing is null. Null or false means the module omits the agent block entirely. True means the block is declared with enabled true, timeout 15m, trim false, type virtio. The v9 module always set agent enabled true, and its plan showed a + agent block on VM 118, whose live agent is off or absent."
  type        = bool
  default     = null
}

variable "bridge" {
  description = "Bridge from live config, e.g. vmbr0. No default, every entry in tfvars sets it."
  type        = string
}

variable "firewall" {
  description = "NIC firewall from live /config, per VM. Null means unknown, omit it, never guess true."
  type        = bool
  default     = null
}

variable "cdrom_file_id" {
  description = "CDROM file_id from live /config, e.g. local:iso/ubuntu-24.04-live-server-amd64.iso, or none. None is a real live value, VM 151 live file_id is none on ide2, and the module includes a cdrom block for it. Null or empty means no cdrom in live config, omit the block. Do not force the ubuntu24 iso."
  type        = string
  default     = null
}

variable "cdrom_interface" {
  description = "CDROM interface from live /config, e.g. ide2. Null means ide2 when a cdrom block is used."
  type        = string
  default     = null
}

variable "tags" {
  type    = list(string)
  default = []
}

variable "ostype" {
  description = "Proxmox ostype from live config, e.g. l26. No fallback, every entry in tfvars sets it."
  type        = string
}

variable "machine" {
  description = "Proxmox machine type from live config, e.g. q35. Empty means not set in config."
  type        = string
  default     = ""
}
