# Per-VM values needed, v6, final 1 VM to change, 2026-12-03

Plan v5 result, after a fresh fetch with a fresh token and cp
v1plus to terraform/vms.auto.tfvars: 51 to import, 0 to add, 1
to change, 0 to destroy. The 1 VM is 149
d-as-ap-coe-hrbr-8-205, Harbor registry. Grep: ~ initialization
{, + datastore_id = "local-lvm".

## v6, VM 149, initialization, ignore it, do not declare it

VM 149 live has an initialization block with upgrade false and
all other fields null. Declaring the block in v5 made the
provider default datastore_id to "local-lvm", which is not
live, so the v5 plan wanted to add datastore_id local-lvm to
VM 149. That is worse than omitting the block. Fix in v6: no
initialization block in terraform/modules/vm/main.tf, and the
VM resource has lifecycle { ignore_changes = [initialization] },
with a comment explaining why. Upstream later removed
initialization.upgrade because it cannot be reliably set (bpg
commit 2b7dd08, "Can't be reliably set, it is TRUE by default
in PVE"), so ignoring it is the right call. With a 0-change
plan, apply makes no VM change and never touches
initialization. initialization_upgrade is still captured by
fetch.py v3.3 into the CSV and the v1plus tfvars, for audit
only, documented as such in
terraform/modules/vm/variables.tf, passed through but
intentionally not used by the module. Do not re-add an
initialization block without re-checking the plan for VM 149
first. Description "Managed by Terraform." and hotplug
"network,disk,usb" for 149, cpu affinity "0,1" for 131, and
cdrom file_id "none" for 151 all matched in v5 and are
unchanged in v6.

## v5, final 3 VMs to change, 2026-12-03

## v5, VM 131, cpu affinity

VM 131 p-as-k8-bpp-ctr2-10-10, K8s master2, prod. Only change in
its block: cpu affinity "0,1" -> null. All other cpu fields match:
cores 2, hotplugged 2, numa true, sockets 1, type host. Disk is
raw, 60 GB, iothread true, replicate true. Fix: fetch.py v3.3
captures cpu affinity per VM from /config key "affinity", module
cpu block sets affinity, null means omit. New CSV column CPU
Affinity, new v1plus field cpu_affinity.

## v5, VM 149, description and initialization

VM 149 d-as-ap-coe-hrbr-8-205, Harbor registry, dev. Changes in
its block: description "Managed by Terraform." -> null, and an
initialization block being removed, upgrade false -> null, all
other initialization fields null. hotplug "network,disk,usb" is
shown with no change marker, it already matches by the provider
computed value, but it is now captured per VM anyway. Fix:
fetch.py v3.3 captures description per VM from /config key
"description", hotplug per VM from /config key "hotplug", and
initialization upgrade per VM from /config key "ciupgrade",
0 false, 1 true, missing null. Module sets description and
hotplug top level, and adds a dynamic initialization block
with upgrade only when initialization_upgrade is not null.
Why a block, not lifecycle ignore_changes: the initialization
block is a real live value, not a computed artifact, and the
provider schema for bpg/proxmox 0.125.0 lists
initialization.upgrade as optional and computed, default true
in Proxmox, setting it only allowed for root@pam. Declaring
upgrade false matches live exactly. The mapping is verified,
not guessed: the provider source maps initialization.upgrade
to PVE ciupgrade (Upgrade CustomBool json:"ciupgrade,omitempty").
Caveat, in modules/vm/main.tf: upstream later removed
initialization.upgrade because it cannot be reliably set (bpg
commit 2b7dd08, "Can't be reliably set, it is TRUE by default
in PVE"). With a 0-change plan, apply makes no VM change and
never tries to set it. If a future apply ever tries to set
upgrade, switch the block to lifecycle ignore_changes instead.

## v5, VM 151, cdrom file_id none

VM 151 d-as-ap-coe-nbrd-10-93, NetBird. Only change in its block:
cdrom being removed, enabled false -> null, file_id "none" ->
null, interface "ide2" -> null. Live cdrom file_id is literally
"none", not a real iso and not no cdrom. v3 and v4 were wrong
here: the module omitted the cdrom block when file_id was
"none", and the plan removed the live cdrom. Fix in v5: the
module dynamic cdrom block now includes file_id "none".
Null or empty still omits the block. fetch.py already wrote
"none" to the CSV and tfvars, only the module changed. New
v1plus field cdrom_file_id stays "none" for this VM.

## v5, how to re-fetch and re-plan, from the beginning

```
cd ~/Desktop/ldc
unzip ldc-clean-2026-12-03-v5.zip
cd ldc-clean-2026-12-03-v5
/usr/bin/python3 -m venv .venv
source .venv/bin/activate
pip install requests
export PVE_TOKEN_ASHWATHAMA='vishal@pam!vishal_read_only=<fresh secret>'
python3 fetch.py --host ashwathama.opstree.net --node op-srv-01 --out out/ashwathama_vms_config.csv --tfvars vms.auto.tfvars --tfvars-v1 vms-v1.auto.tfvars --tfvars-v1plus vms-v1plus.auto.tfvars --inventory-out out/ashwathama_vms_inventory.csv
cp vms-v1plus.auto.tfvars terraform/vms.auto.tfvars
cd terraform
export TF_VAR_proxmox_endpoint='https://192.168.10.211:8006/api2/json'
export TF_VAR_proxmox_api_token='vishal@pam!vishal_read_only=<fresh secret>'
terraform init
terraform fmt -check -recursive
terraform validate
terraform plan -no-color > /tmp/plan.txt 2>&1
grep "Plan:" /tmp/plan.txt
```

Single quotes only around the token, double quotes break on
the !. Do not paste the token in chat. Expected: 51 to import,
0 to add, 0 to change, 0 to destroy. If any VM still shows a
change, paste that VM block, do not apply. New CSV columns in
v5, appended at the end: CPU Affinity, Hotplug, Initialization
Upgrade. Description was already in the config CSV.

---

# Per-VM values needed, v4, 8 VMs to change, 2026-12-03

Plan v3 result: 51 to import, 0 to add, 8 to change, 0 to destroy.
The 8 VMs are: 111, 131, 135, 149, 150, 151, 154, 159.
This file now covers v4. The v2 18 VM section below is kept for
history, do not reuse its counts for the v4 plan.

## v4, what the v3 grep proves

Counts are from Vishal's /tmp/plan.txt, grep of the v3 plan.
Computed fields, ignore them, they are not real changes:
- 1x ipv4_addresses, ipv6_addresses, network_interface_names,
  [] to (known after apply), for the one numa VM below.

Real changes, by field:
- on_boot, 4x: live false, module true. Field needed: on_boot.
- cpu numa, 1x: live true, module false. hotplugged, 1x: live 2,
  module 0. network_device queues, 1x: live 4, module 0. These
  three are one VM, identity unknown from the grep alone.

## v4, the on_boot diagnosis

fetch.py v3.1 parse_onboot returned None when the config key
"onboot" was missing. The module then omitted on_boot, and the
bpg provider defaults on_boot to true. Live Proxmox treats a
missing onboot key as 0, meaning do not start on node boot.
So those 4 VMs showed false -> true in plan, even though the
live value is false. Fix in v4: parse_onboot returns False for
a missing key, never None. fetch.py v3.2 always writes a bool
for on_boot, so the provider true default can never turn a
missing onboot into true again. Same check was done for
started: a missing status is unknown, not stopped, because
/status/current always returns a status string for a VM that
exists, and a missing value means the status fetch failed.
Returning False there would invent a stopped VM, so started
stays None when unknown, and the plan shows it instead.

## v4, numa, hotplugged, queues

These three are now captured per VM by fetch.py v3.2 and passed
to the module as per-VM inputs, null means omit:
- cpu numa: Proxmox /config key "numa", 1 is true, 0 is false,
  missing is 0. Provider cpu.numa defaults to false, verified
  from the provider schema (terraform providers schema -json,
  bpg/proxmox 0.125.0).
- cpu hotplugged: Proxmox /config key "vcpus". The bpg provider
  maps cpu.hotplugged to PVE vcpus=N, verified from the provider
  audit doc, which states cpu.hotplugged is PVE vcpus=N, and
  from the Proxmox hotplug wiki, which states vcpus is the
  number of vCPUs plugged in when the VM starts, max is
  sockets * cores. If vcpus is absent, hotplugged is 0, the
  provider default. The raw vcpus value is also written to the
  config CSV as CPU VCPUs Raw, so the next plan can be checked
  against it. If that mapping is wrong for the live VM, the
  next plan will still show a hotplugged diff for that one VM,
  and the CSV value will show why.
- NIC queues: Proxmox /config net0 option "queues", parsed as
  an integer. The v3 grep line was the network_device queues,
  4 -> 0, not the disk queues. The module now sets
  network_device queues per VM, null means omit.

## v4, the other 3 VMs, unresolved, do not guess

The grep counts account for 5 of the 8 VMs: 4 with on_boot
and 1 with numa, hotplugged and queues. The other 3 VMs show
no field change in the aggregate grep, only the resource line
"will be updated in-place". That does not prove they have no
change, it proves the aggregate grep cannot identify them.
Possible causes, all unproven: their diff is only a computed
value, their diff line does not match the grep pattern, or
their diff is a block add or remove shown with - or + lines
instead of ~. Do not guess which 3 VMs they are, and do not
guess the field. Get their full plan blocks before applying.

Run this after the v4 re-plan, it prints the changed lines
for each of the 8 VMs separately:

```
terraform plan -no-color > /tmp/plan-v4.txt 2>&1
grep "will be updated in-place" /tmp/plan-v4.txt
grep -E "^\s+~ " /tmp/plan-v4.txt | sort | uniq -c | sort -rn
for id in 111 131 135 149 150 151 154 159; do echo "== $id =="; grep -A 120 "module.vm\[\"$id\"\]" /tmp/plan-v4.txt | grep -E "~|->|known after apply" | head -20; done
```

If the 3 VMs are still unexplained after that, paste their
full blocks, do not apply.

## v4, how to re-fetch and re-plan

```
cd ~/Desktop/ldc/ldc-clean-2026-12-03-v4
export PVE_TOKEN_ASHWATHAMA='vishal@pam!vishal_read_only=<fresh secret>'
python3 fetch.py --host ashwathama.opstree.net --node op-srv-01 --out out/ashwathama_vms_config.csv --tfvars vms.auto.tfvars --tfvars-v1 vms-v1.auto.tfvars --tfvars-v1plus vms-v1plus.auto.tfvars --inventory-out out/ashwathama_vms_inventory.csv
cp vms-v1plus.auto.tfvars terraform/vms.auto.tfvars
cd terraform
export TF_VAR_proxmox_endpoint='https://192.168.10.211:8006/api2/json'
export TF_VAR_proxmox_api_token='vishal@pam!vishal_read_only=<fresh secret>'
terraform init
terraform fmt -check -recursive
terraform validate
terraform plan -no-color
```

Expected after the v4 re-fetch: 51 to import, 0 to add, 0 to
change, 0 to destroy, if the 3 unexplained VMs were on_boot
or numa related and the grep undercounted them. If 3 remain,
they are the unresolved VMs above, paste their blocks, do
not apply. New CSV columns in v4, appended at the end: CPU
NUMA, CPU Hotplugged, CPU VCPUs Raw, NIC Queues. On Boot is
now always true or false, never blank.

---

# Per-VM values needed, 18 VMs to change, 2026-12-03

Plan v2 result: 51 to import, 0 to add, 18 to change, 0 to destroy.
The 18 VMs are: 111, 119, 126, 131, 132, 135, 141, 142, 144, 149, 150, 151, 154, 156, 158, 159, 161, 162.

## Why a single module default failed

The v2 module set the same values for every VM: cpu type host,
scsi_hardware virtio-scsi-single, firewall true, disk file_format
qcow2, iothread true, on_boot true, started true, cdrom ubuntu24
iso on ide2. That was right for 33 VMs and wrong for these 18.
The values differ per VM, so they must be per-VM inputs, not a
module default. In v3 the module has no such defaults. Null means
unknown, the argument is omitted, and plan will show the difference
until the real per-VM value is supplied by a fresh fetch.

## What the grep summary shows, by field

Counts are from Vishal's /tmp/plan.txt, grep of the v2 plan.
Computed fields, ignore them, they are not real changes:
- 8x ipv4_addresses, ipv6_addresses, network_interface_names,
  [] to (known after apply)

Real changes, by field:
- cpu type, 6x: live "x86-64-v2-AES", module "host". Field needed:
  cpu_type, from /config key "cpu".
- firewall, 6x: live false, module true. Field needed: firewall,
  from /config net0 key "firewall".
- disk file_format, 5x: live "raw", module "qcow2". Field needed:
  file_format, from /config scsi0 key "format", or from the volume
  suffix .raw.
- on_boot, 4x: live false, module true. Field needed: on_boot,
  from /config key "onboot", 1 is true, 0 is false.
- cdrom, 3x: one file_id "none" to ubuntu24 iso, one ubuntu22 iso
  to ubuntu24 iso, one ubuntu20 iso to ubuntu24 iso. Field needed:
  cdrom_file_id and cdrom_interface, from /config ide devices
  classified as cdrom. If file_id is "none", no cdrom block.
- started, 2x: live false, module true. Field needed: started,
  from /status/current key "status", running is true, stopped
  is false.
- disk replicate, 2x: live false, proposed true. The v2 module
  did not set replicate, so the proposed true is the provider
  default. Field needed: replicate, from /config scsi0 key
  "replicate".
- disk, 7x, and cpu, 7x: the blocks containing the fields above,
  not separate fields.
- numa, 1x: live true, module false. hotplugged, 1x: live 2,
  module 0. queues, 1x: live 4, module 0. These three are NOT
  captured by fetch.py v3.1 yet. They are a single VM, identity
  unknown from the grep summary alone. Check the full plan block
  for that VM before import, do not guess which VM it is.

## Which VMs need which fields, as far as the grep proves

The grep summary gives counts, not a per-VM map. The per-VM map
comes from the fresh fetch, not from this file. Do not invent
per-VM values here. The 18 IDs above are the only proven list.
The counts above are the only proven field list.

## How to get the per-VM values

Re-run fetch.py v3.1 on Vishal's laptop, with the new
--tfvars-v1plus flag. That file is the per-VM source of truth.

```
cd ~/Desktop/ldc/ldc-clean-2026-12-03-v3
export PVE_TOKEN_ASHWATHAMA='vishal@pam!vishal_read_only=<fresh secret>'
python3 fetch.py --host ashwathama.opstree.net --node op-srv-01 --out out/ashwathama_vms_config.csv --tfvars vms.auto.tfvars --tfvars-v1 vms-v1.auto.tfvars --tfvars-v1plus vms-v1plus.auto.tfvars --inventory-out out/ashwathama_vms_inventory.csv
```

Then check the new config CSV columns: CPU Type, SCSI Hardware,
On Boot, Started, CDROM Interface, CDROM File ID, Disk File
Format, Disk Replicate, Disk Iothread, NIC Firewall. Those columns
were added at the end of the CSV, old columns are unchanged.

Then copy the v1-plus file into the Terraform pack and re-plan:

```
cp vms-v1plus.auto.tfvars terraform/vms.auto.tfvars
cd terraform
terraform plan -no-color
```

Expected after the re-fetch: 51 to import, 0 to add, 0 to change,
0 to destroy, except for the one VM with numa, hotplugged and
queues, if that VM still shows a change. If any VM still shows
a change, paste that VM block, do not apply.

## Multi-disk VMs, still excluded

VMs 100, 118, 146, 160 have multiple data disks and are still
excluded from tfvars by fetch.py, on purpose. Their primary disk
is ambiguous. They are not in the 51, and they are not in the
18. Fix them separately, by checking out/ashwathama_vms_disks.csv
and picking the primary disk per VM.
