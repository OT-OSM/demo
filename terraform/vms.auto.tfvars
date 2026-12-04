vms = {
  "100" = {
    name                   = "p-as-sw-ldc-bckp-10-120"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 1
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "x86-64-v2-AES"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 512
    memory_ignore          = true
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      },
      {
        interface    = "scsi1"
        datastore_id = "local"
        size_gb      = 700
        file_format  = "qcow2"
        iothread     = true
        backup       = false
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/proxmox-backup-server_3.3-1.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "backup.ashwathama.opstree.net",
      "ip-192.168.10.120",
      "owner-anurag-laldher-opstree",
      "proxmox-backup-server"
    ]
  }
  "102" = {
    name                   = "s-as-mw-coe-prxy-8-2"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "17-06-26",
      "30",
      "coe",
      "haproxy",
      "hoop",
      "ip-192.168.8.2",
      "owner-mahesh-opstree",
      "ubuntu-24"
    ]
  }
  "104" = {
    name                   = "d-as-ap-coe-expt-8-83"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 4224
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "experimental",
      "hoop",
      "ip-192.168.8.83",
      "owner-samyak-jain-opstree",
      "playground",
      "ubuntu-24"
    ]
  }
  "105" = {
    name                   = "d-as-db-coe-rdis-8-78"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 1
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 1024
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "02-12-25",
      "hoop",
      "ip-192.168.8.78",
      "owner-mahesh-opstree",
      "redis",
      "ubuntu-24"
    ]
  }
  "107" = {
    name                   = "d-as-ap-bpp-wrks-8-11"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 4
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 16384
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 100
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "192.168.8.11",
      "30",
      "30-11-26",
      "bpprod",
      "bpworks",
      "hoop",
      "twinkle-bhardwaj-opstree",
      "ubuntu-24"
    ]
  }
  "109" = {
    name                   = "p-as-ap-bpp-bpip-8-3"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 8
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 16384
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 200
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "18-11-26",
      "192.168.8.3",
      "bpprod",
      "buildpiper",
      "hoop",
      "siddharth-gupta-opstree",
      "ubuntu-24"
    ]
  }
  "110" = {
    name                   = "d-as-ap-coe-envy-8-154"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "19-02-26",
      "192.168.8.154",
      "abhshek-saini-gurukul",
      "hoop",
      "ubuntu-24",
      "week"
    ]
  }
  "111" = {
    name                   = "p-as-oly-bpp-grfn-8-9"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 1
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = false
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 50
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "192.168.8.9",
      "24-08-26",
      "bpprod",
      "grafana",
      "hoop",
      "monitoring",
      "power-down-27-11-26",
      "siddharth-gupta-opstree",
      "ubuntu-24"
    ]
  }
  "112" = {
    name                   = "d-as-db-coe-perc-8-55"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 50
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "06-11-26",
      "192.168.8.55",
      "30",
      "coe",
      "hoop",
      "percona-mysql",
      "ubuntu-24",
      "vishal-tyagi"
    ]
  }
  "113" = {
    name                   = "q-as-ap-bpp-ntrs-8-16"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 8
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 16384
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 100
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "192.68.8.16",
      "22-10-26",
      "30",
      "automatic_ally",
      "bpprod",
      "hoop",
      "naturis",
      "shubham-sarawat-opstree",
      "ubuntu-24"
    ]
  }
  "114" = {
    name                   = "d-as-db-coe-psql-8-79"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 50
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "02-12-25",
      "192.168.8.79",
      "hoop",
      "mahesh-opstree",
      "postgresql",
      "ubuntu-24"
    ]
  }
  "116" = {
    name                   = "d-as-db-coe-clck-9-63"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 4
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 4096
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "192.168.9.63",
      "26-02-26",
      "30",
      "aniruddh-bhatia",
      "hoop",
      "role-clickhouse",
      "role_clickhouse"
    ]
  }
  "117" = {
    name                   = "d-as-sw-coe-llm-9-106"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "13-01-26",
      "192.168.9.106",
      "30",
      "abdul-qadir-opstree",
      "hoop",
      "llm-model",
      "ubuntu-24"
    ]
  }
  "118" = {
    name                   = "proxmox-test"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 4
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = false
    started                = false
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 8192
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 100
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      },
      {
        interface    = "scsi1"
        datastore_id = "local"
        size_gb      = 50
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      },
      {
        interface    = "scsi2"
        datastore_id = "local"
        size_gb      = 50
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = "ovmf"
    agent_enabled   = null
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/Proxmox-VE-8.4.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = "q35"
    tags            = []
  }
  "119" = {
    name                   = "d-as-ap-coe-docs-10-84"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 1
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "x86-64-v2-AES"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 1024
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-22.04.3-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "192.168.10.84",
      "abhishek-dubey-opstree-com",
      "docs.opstree.dev",
      "outline-wiki"
    ]
  }
  "121" = {
    name                   = "d-as-ap-coe-wazu-8-171"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 4
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 8192
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 100
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "17-02-26",
      "192.168.8.171",
      "coe",
      "hoop",
      "neel-kotnis-opstree",
      "role-wazuh",
      "role_wazuh",
      "ubuntu-24",
      "wazuh"
    ]
  }
  "124" = {
    name                   = "d-as-ap-coe-wazu-8-5"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 4096
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 50
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "13-07-26",
      "192.168.8.5",
      "7",
      "coe",
      "divya-mishra-opstree",
      "hoop",
      "ubuntu-24",
      "wazuh"
    ]
  }
  "126" = {
    name                   = "pp-as-ap-bpi-rapl-8-28"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "x86-64-v2-AES"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 4096
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 50
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "192.168.8.28",
      "monideep-opstree",
      "rapple",
      "uat",
      "ubuntu-24"
    ]
  }
  "128" = {
    name                   = "p-as-ap-bpp-noms-8-93"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 150
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "10-12-25",
      "192.168.8.93",
      "attendance",
      "frontend",
      "hoop",
      "non-ms",
      "priyanshi-chauhan-opstree"
    ]
  }
  "129" = {
    name                   = "p-as-mw-bpp-ngnx-8-52"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 1
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 1024
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "10-12-25",
      "192.168.8.52",
      "bpprod",
      "hoop",
      "lb",
      "mw",
      "nginx",
      "priyanshi-chauhan-opstree",
      "ubuntu-24"
    ]
  }
  "131" = {
    name                   = "p-as-k8-bpp-ctr2-10-10"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = "0,1"
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = true
    cpu_hotplugged         = 2
    nic_queues             = null
    memory_mb              = 6144
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 60
        file_format  = "raw"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = null
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "192.168.10.10",
      "abhishek-dubey-opstree",
      "bp",
      "k8s",
      "master2",
      "permanent",
      "prod",
      "ubuntu"
    ]
  }
  "132" = {
    name                   = "p-as-ap-bpp-vapt-10-221"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 8
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "x86-64-v2-AES"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 8192
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 100
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = null
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "192.168.10.221",
      "24-06-2025",
      "bp-selenium-grid-1",
      "bpprod",
      "ram-sujan-opstree",
      "vapt-test"
    ]
  }
  "133" = {
    name                   = "d-as-db-coe-perc-8-56"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 50
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "06-11-26",
      "192.168.8.56",
      "30",
      "coe",
      "hoop",
      "percona-mysql",
      "ubuntu-24",
      "vishal-tyagi"
    ]
  }
  "135" = {
    name                   = "s-as-ap-bpp-perf-8-4"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 8
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = false
    started                = false
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 8192
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 50
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "192.168.8.4",
      "25-06-26",
      "bpprod",
      "hoop",
      "perfeasy",
      "power-down-27-11-26",
      "siddharth-gupta-opstree",
      "ubuntu-24"
    ]
  }
  "136" = {
    name                   = "d-as-db-coe-perc-8-57"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 50
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "06-11-26",
      "192.168.8.57",
      "30",
      "coe",
      "hoop",
      "percona-mysql",
      "ubuntu-24",
      "vishal-tyagi"
    ]
  }
  "137" = {
    name                   = "d-as-ap-coe-orch-8-14"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "192.168.8.14",
      "21-09-26",
      "7",
      "aditi-hagvane",
      "coe",
      "hoop",
      "orchestrator",
      "ubuntu-24"
    ]
  }
  "138" = {
    name                   = "d-as-db-coe-msql-8-103"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 4096
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "192.168.8.103",
      "23-01-26",
      "divya-mishra-gurukul",
      "hoop",
      "mysql",
      "ubuntu-24"
    ]
  }
  "139" = {
    name                   = "p-as-ap-coe-mino-8-18"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 200
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "02-01-26",
      "192.168.8.18",
      "divya-mishra-opstree",
      "hoop",
      "minio",
      "role-minio",
      "role_minio",
      "ubuntu-24"
    ]
  }
  "140" = {
    name                   = "p-as-mw-bpi-ngnx-8-65"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 1
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 1024
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "10-12-25",
      "192.168.8.65",
      "hoop",
      "lb",
      "mw",
      "nginx",
      "priyanshi-chauhan-opstree",
      "ubuntu-24"
    ]
  }
  "141" = {
    name                   = "d-as-db-o1y-perc-8-204"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 4
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 4096
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 100
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = null
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "05-02-26",
      "192.168.8.204",
      "deepak.nishad-opstree.com",
      "hoop",
      "percona",
      "ubuntu-24"
    ]
  }
  "142" = {
    name                   = "p-as-ap-bpp-ucpr-8-48"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 1
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 1024
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = false
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "13-12-25",
      "192.168.8.48",
      "harshit-verma-opstree",
      "hoop",
      "ubuntu-24",
      "uniteconpro"
    ]
  }
  "143" = {
    name                   = "p-as-ap-coe-orch-8-34"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "18-12-25",
      "192.168.8.34",
      "divya-mishra-gurukul",
      "hoop",
      "month"
    ]
  }
  "144" = {
    name                   = "d-as-mw-coe-cnsl-8-35"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "raw"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "192.168.8.35",
      "25-02-26",
      "30",
      "anitha-annem-opstree",
      "consul",
      "consul_server",
      "hoop",
      "role-consul_server",
      "role_consul_server"
    ]
  }
  "145" = {
    name                   = "d-as-db-coe-perc-8-61"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 4096
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 100
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "192.168.8.61",
      "26-03-26",
      "coe",
      "db",
      "hoop",
      "percona",
      "percona-slave",
      "role_mysql",
      "role_slavemysql",
      "ubuntu-24",
      "varun-arora-opstree"
    ]
  }
  "146" = {
    name                   = "d-as-db-cmn-kfka-8-187"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = false
    started                = false
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 4096
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 50
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      },
      {
        interface    = "scsi1"
        datastore_id = "local"
        size_gb      = 50
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = null
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "06-04-26",
      "192.168.8.187",
      "7",
      "hoop",
      "kafka",
      "ubuntu-24",
      "vivek-kumar-opstree"
    ]
  }
  "147" = {
    name                   = "d-as-mw-coe-ngnx-8-89"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "192.168.8.89",
      "23-01-26",
      "divya-mishra-gurukul",
      "ha",
      "hoop",
      "nginx-reverse-proxy",
      "ubuntu-24"
    ]
  }
  "148" = {
    name                   = "s-as-db-coe-psql-8-19"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 50
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "18-05-26",
      "192.168.8.19",
      "30",
      "db",
      "etcd",
      "hoop",
      "patroni",
      "postgres",
      "postgresql",
      "shanu-dayal-gurukul",
      "ubuntu-24"
    ]
  }
  "149" = {
    name                   = "d-as-ap-coe-hrbr-8-205"
    node                   = "op-srv-01"
    description            = "Managed by Terraform."
    hotplug                = "network,disk,usb"
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = false
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 4096
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 100
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = false
      }
    ]
    bios            = "seabios"
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = null
    cdrom_interface = null
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "192.168.8.205",
      "app",
      "ashwathama",
      "coe",
      "coe-harbor",
      "dev",
      "divya-mishra-opstree",
      "harbor",
      "registry",
      "standard",
      "ubuntu-24"
    ]
  }
  "150" = {
    name                   = "d-as-ap-coe-jenk-10-114"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "x86-64-v2-AES"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = false
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 4096
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 100
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "192.168.10.114",
      "abhishek-dubey-opstree",
      "jenkins.opstree.dev"
    ]
  }
  "151" = {
    name                   = "d-as-ap-coe-nbrd-10-93"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "x86-64-v2-AES"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 4096
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = null
    cdrom_file_id   = "none"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "192.168.10.93",
      "abhishek-dubey-opstree",
      "netbird-agent"
    ]
  }
  "152" = {
    name                   = "p-as-mw-coe-kclk-8-30"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 4096
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "02-01-26",
      "192.168.8.30",
      "divya-mishra-gurukul",
      "hoop",
      "keycloak",
      "keycloak_server",
      "role-keycloak",
      "role_keycloak",
      "ubuntu-24"
    ]
  }
  "153" = {
    name                   = "p-as-mw-bpi-ngnx-8-41"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 1
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 1024
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "10-12-25",
      "192.168.8.41",
      "hoop",
      "middleware",
      "nginx",
      "priyanshi-chauhan-opstree",
      "ubuntu-24"
    ]
  }
  "154" = {
    name                   = "p-as-ap-bpp-bplc-8-32"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = false
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "15-09-26",
      "192.168.8.32",
      "bp-license",
      "bpprod",
      "hoop",
      "siddharth-gupta-opstree",
      "time-basetag",
      "ubuntu-24"
    ]
  }
  "156" = {
    name                   = "d-as-db-coe-clck-8-24"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 4
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 4096
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 50
        file_format  = "raw"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "192.168.8.24",
      "26-02-26",
      "30",
      "aniruddh-bhatia",
      "clickhouse",
      "hoop",
      "role-clickhouse",
      "role_clickhouse",
      "ubuntu-24"
    ]
  }
  "158" = {
    name                   = "p-as-k8-coe-msr1-8-46"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 4
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 8192
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 100
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = null
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "11-03-26",
      "192.168.8.46",
      "abhishek-dubey-opstree",
      "hoop",
      "k8-master-1",
      "ubuntu-24"
    ]
  }
  "159" = {
    name                   = "p-as-k8-coe-wrk1-8-94"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 6
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = 4
    memory_mb              = 12288
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 100
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = null
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "11-03-26",
      "192.168.8.94",
      "abhishek-dubey-opstree",
      "hoop",
      "k8-worker-1",
      "ubuntu-24"
    ]
  }
  "160" = {
    name                   = "d-as-db-cmn-kfka-8-209"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = false
    started                = false
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 4096
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 50
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      },
      {
        interface    = "scsi1"
        datastore_id = "local"
        size_gb      = 50
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = null
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "06-04-26",
      "192.168.8.209",
      "7",
      "hoop",
      "kafka",
      "ubuntu-24",
      "vivek-kumar-opstree"
    ]
  }
  "161" = {
    name                   = "d-as-db-coe-perc-8-77"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 4096
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 100
        file_format  = "raw"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "192.168.8.77",
      "26-03-26",
      "coe",
      "db",
      "hoop",
      "percona",
      "percona-master",
      "role-mysql",
      "role_agentmysql",
      "role_mysql",
      "ubuntu-24",
      "varun-arora-opstree"
    ]
  }
  "162" = {
    name                   = "pp-as-ap-bpi-rapl-10-230"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 4
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "x86-64-v2-AES"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 10240
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 90
        file_format  = "raw"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-20.04.6-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "192.168.10.230",
      "bpimpl",
      "ems-pre-prod",
      "monideep-opstree",
      "rapple.opstree.dev"
    ]
  }
  "165" = {
    name                   = "q-as-app-bpi-rapl-8-8"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 4096
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 50
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "19-08-26",
      "192.168.8.8",
      "hoop",
      "monideep-opstree",
      "qa",
      "rapple",
      "shubham-sarawat-opstree",
      "ubuntu-24"
    ]
  }
  "166" = {
    name                   = "d-as-db-coe-orch-8-12"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "04-05-26",
      "192.168.8.12",
      "hoop",
      "percona-orchestration",
      "percona-orchestrator",
      "rajnish-sharma-gurukul",
      "ubuntu-24"
    ]
  }
  "168" = {
    name                   = "d-as-mw-coe-snti-8-25"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 4096
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "0",
      "192.168.8.25",
      "28-05-26",
      "coe",
      "hoop",
      "liyakath-ali-gurukul",
      "redis-replica",
      "sentinel",
      "ubuntu-24"
    ]
  }
  "169" = {
    name                   = "d-as-db-coe-prxy"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 50
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "06-11-26",
      "30",
      "coe",
      "hoop",
      "ip",
      "proxy-sql",
      "ubuntu-24",
      "vishal-tyagi"
    ]
  }
  "170" = {
    name                   = "d-as-db-coe-perc-8-36"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 4096
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "192.168.8.36",
      "28-05-26",
      "7",
      "coe",
      "hoop",
      "percona",
      "percona-master-test",
      "rajnish-sharma-gurukul",
      "ubuntu-24"
    ]
  }
  "171" = {
    name                   = "d-as-db-coe-perc-8-37"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = true
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "192.168.8.37",
      "28-05-26",
      "7",
      "coe",
      "hoop",
      "percona",
      "percona-slave-test",
      "rajnish-sharma-gurukul",
      "ubuntu-24"
    ]
  }
}

templates = {
  "101" = {
    name                   = "ubuntu-24"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = false
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 60
        file_format  = "raw"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags            = []
  }
  "125" = {
    name                   = "ubuntu-24-revised"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = false
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-24.04-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags = [
      "date",
      "duration",
      "hoop",
      "ip",
      "owner",
      "team",
      "tool",
      "ubuntu-24"
    ]
  }
  "127" = {
    name                   = "amazon-linux"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 1
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = true
    started                = false
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 1024
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 25
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = null
    cdrom_interface = null
    ostype          = "l26"
    machine         = null
    tags            = []
  }
  "157" = {
    name                   = "ubuntu-22"
    node                   = "op-srv-01"
    description            = null
    hotplug                = null
    cpu                    = 2
    cpu_affinity           = null
    initialization_upgrade = null
    cpu_type               = "host"
    scsi_hardware          = "virtio-scsi-single"
    on_boot                = false
    started                = false
    cpu_numa               = false
    cpu_hotplugged         = 0
    nic_queues             = null
    memory_mb              = 2048
    memory_ignore          = false
    disks = [
      {
        interface    = "scsi0"
        datastore_id = "local"
        size_gb      = 30
        file_format  = "qcow2"
        iothread     = true
        backup       = null
        replicate    = null
      }
    ]
    bios            = null
    agent_enabled   = true
    bridge          = "vmbr0"
    firewall        = true
    cdrom_file_id   = "local:iso/ubuntu-22.04.3-live-server-amd64.iso"
    cdrom_interface = "ide2"
    ostype          = "l26"
    machine         = null
    tags            = []
  }
}
