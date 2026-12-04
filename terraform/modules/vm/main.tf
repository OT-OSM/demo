# Clean rebuild v6, 2026-12-03. Per-VM values only, no module defaults.
# v9, 2026-12-04: all data disks, and bios per VM. Do NOT apply v8.
# v8 declared only one disk, scsi0, so its plan wanted to delete
# every second disk: VM 100 scsi1 700 GB, VM 118 scsi1 50 GB and
# scsi2 50 GB, VM 146 scsi1 50 GB, VM 160 scsi1 50 GB. v9 uses a
# dynamic disk block over var.disks, one block per live data disk.
# v8 also never captured bios, so its plan showed VM 118 bios
# ovmf -> seabios. v9 sets bios from fetch.py 3.5, null means
# omit it, never a guessed seabios.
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
# which comes from a live fetch.py 3.5 run. Null means unknown,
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
  # v13, 2026-12-04: on_boot and started come from the live
  # fetch per resource, for templates exactly as for VMs.
  # v12 forced on_boot false and started false for every
  # template, and the v12 plan showed on_boot true -> false
  # for templates 101, 125 and 127, whose live /config has
  # onboot set. The other 4 templates have no onboot key, so
  # parse_onboot gives False, which matches live. A template
  # with on_boot true does not start: template = true means
  # Proxmox never starts it, and live started is false for
  # all 7 templates, their status is stopped. Do NOT force
  # on_boot or started false for templates again, it disagrees
  # with live and shows as a change on every plan.
  on_boot  = var.on_boot
  started  = var.started
  bios     = var.bios
  template = var.template

  cpu {
    cores      = var.cpu_cores
    type       = var.cpu_type
    numa       = var.cpu_numa
    hotplugged = var.cpu_hotplugged
    affinity   = var.cpu_affinity
  }

  # Memory is a dynamic block, not a static one, on purpose.
  # v11, 2026-12-04: the v10 plan showed, on VM 100 only, a
  # + memory block, dedicated 512, floating 0, keep_hugepages
  # false, shared 0, even though live /config for VM 100 has
  # only "memory": "512" and "agent": "1", no balloon key, no
  # bios key, no machine key, and CSV and tfvars both say RAM
  # 512. The provider import did not populate the memory block
  # in state for this VM, so a declared block looks like a new
  # block to Terraform. It is a provider import gap, not a real
  # RAM change. When memory_ignore is true, which fetch.py 3.7
  # writes only for VM 100, the block is omitted and live RAM
  # 512 stays untouched. For the other 54 VMs the block is
  # declared exactly as before, dedicated = memory_mb, so RAM
  # drift is still visible in plan. To change VM 100 RAM later,
  # remove VM 100 from MEMORY_IGNORE_VM_IDS in fetch.py first,
  # regenerate tfvars, and re-check the plan. A lifecycle
  # ignore_changes on memory cannot be conditional per VM in
  # Terraform, the block arguments must be literal, so the
  # dynamic block is used instead. Do NOT add a blanket
  # ignore_changes = [memory] here, it would hide real RAM
  # drift for all 55 VMs.
  dynamic "memory" {
    for_each = var.memory_ignore == true ? [] : [1]
    content {
      dedicated = var.memory_mb
    }
  }

  # One disk block per live data disk. Single-disk VMs get one
  # block, VM 100 gets scsi0 30 GB and scsi1 700 GB, VM 118 gets
  # scsi0, scsi1 and scsi2, VM 146 and 160 get scsi0 and scsi1.
  # The values come from fetch.py 3.5, per disk, per VM. No
  # lifecycle ignore_changes on disk: ignoring it would hide a
  # real disk drift, and it would hide a disk deletion again.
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

  # Agent only when live agent is enabled. The v9 module always
  # set agent enabled true, and its plan showed a + agent block
  # on VM 118, whose live agent is off or absent. When
  # agent_enabled is true, the block is exactly as before:
  # enabled true, timeout 15m, trim false, type virtio, which
  # matched the 51 VM clean plan. When it is null or false,
  # the block is omitted entirely, it is not set to false.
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
