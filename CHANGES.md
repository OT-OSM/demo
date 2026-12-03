# CHANGES.md: clean rebuild 2026-12-03, from the old packs

## v7, 2026-12-03, GitHub-ready, plan pipeline

- Workflow moved from terraform/.github/workflows/ to
  .github/workflows/terraform-plan.yml at the repo root, and
  terraform/.github/ deleted. GitHub only reads the repo root
  location, the old location never ran.
- Workflow name and comments fixed from all 62 VMs to 51 VMs.
  62 is how many were fetched from op-srv-01, 51 is how many
  are in terraform/vms.auto.tfvars.
- All Terraform steps now run with working-directory terraform.
- New root .gitignore, see that file. New GITHUB.md with what
  to push, what not to push, secrets setup, git push commands,
  and how to run the plan from Actions.
- No VM, module, fetch or tfvars change in v7. Plan v6 was
  clean, 51 to import, 0 to add, 0 to change, 0 to destroy.

Folder: ldc-clean-2026-12-03. Built new, not patched in place.
Sources: M1 fetch.py v2 and tests, M2 reconcile.py and the 30 Nov
pasted list, the full 62 pack, and CONTEXT.md.

## fetch.py, version 3, from M1 version 2

Kept from version 2: all disks and NICs, CD-ROM and cloud-init
separated, fractional G and T sizes without truncation, template
status and sockets exported, structured run summary, partial
runs .PARTIAL with exit 1, previous outputs preserved, HCL
escaping with json.dumps, unknown values null, credentials from
env var only, GET only, TLS verification explicit OFF.

New in version 3:
- --inventory-out, default out/ashwathama_vms_inventory.csv.
  One row per listed VM, with VM ID, name, node, status,
  template flag, CPU, sockets, RAM MB, data disk count, NIC
  count. Templates and excluded VMs are in the inventory even
  when they are excluded from tfvars.
- --tfvars-v1, for example vms-v1.auto.tfvars. Writes the v1
  schema tfvars for the terraform/ pack in this folder, using
  the first data disk and first NIC only, with a warning when
  a VM has more. The default --tfvars stays v2 schema.
- Tests: 2 new tests, inventory and v1 output for VM 109, and
  inventory including a template excluded from tfvars.
  Total: Ran 17 tests, OK, with the sheet tests.

## sheet.py, new

Generates the 28 sheet columns in sheet order from fetch.py
output. HDD GB is the sum of data disks from the disks CSV,
cloud-init and CD-ROM are not counted. Tool and Team are the
raw name tokens. IP, O.S., Owner and Date Created come from
tags. Duration is days from Date Created to the run date.
Weekly, storage, costing and backup columns stay blank, they
are not in fetch.py output and are not guessed. Tested on
synthetic fetch output only, not on live data.

## RECONCILIATION.md, new, and data/

- data/list-b-30-nov-pasted.tsv: the 30 Nov list as pasted, 49 rows.
- data/reconciliation.csv: reconcile.py output on the two lists.
- RECONCILIATION.md: exact counts, added 13 vs pasted, removed 0,
  common 49, missing serials 1, 28, 33 and 45, the mapping of
  those serials by ID order, RAM mismatches on 139 and 168,
  template candidates, and the exact ask to close it.
- Correction to the earlier claim: the missing serials are 1, 28,
  33 and 45, four rows, not five. Serial 44 is present, it is
  VM 159. The pasted list has 49 rows, not 48.

## terraform/, clean pack, from the full 62 pack

Kept: all 62 VMs, v1 schema matching the pasted tfvars exactly,
import blocks for_each with the full resource address
module.vm[each.key].proxmox_virtual_environment_vm.this,
workflow fmt, init, validate, plan only, no apply, no destroy,
no import command.

Changed, clean:
- modules/vm/main.tf is written new: it declares
  required_providers bpg/proxmox ~> 0.81, which was the known
  defect in the original modular pack.
- modules/vm/variables.tf: datastore_id and bridge have NO
  defaults now. The old defaults were local-lvm and vmbr0,
  and local-lvm was wrong for Ashwathama. Every tfvars entry
  sets them explicitly.
- modules/vm/main.tf: the operating_system fallback to "l26"
  is removed. ostype comes straight from tfvars, all 62
  entries set it.
- scripts/fetch_vm_config.py and scripts/generate_vms.py from
  the old pack are NOT copied here. fetch.py v3 in the parent
  folder is the fetcher, scripts/reconcile.py is the
  reconciliation script.
- .terraform.lock.hcl is kept, bpg/proxmox v0.125.0.

Validation here, Terraform 1.16.1:
- terraform fmt -check -recursive, exit 0
- terraform init, succeeded, bpg/proxmox v0.125.0
- terraform validate -no-color, Success, exit 0
- terraform plan, NOT run, no credentials here, host not reachable

## What is NOT in this folder, on purpose

- No state file, no backend block. State is local for the plan
  test only, S3 backend before any apply.
- No VM 109 only pack. The scope is all 62 VMs.
- No hand edited tfvars or sheet. Both are generated from fetch.py.

## v3, 2026-12-03, per-VM values, 18 to change fixed in design

Plan v2 was 51 to import, 0 to add, 18 to change, 0 to destroy.
The 18 VMs are 111, 119, 126, 131, 132, 135, 141, 142, 144, 149,
150, 151, 154, 156, 158, 159, 161, 162. The v2 module guessed
host, firewall true, qcow2, virtio-scsi-single and the ubuntu24
cdrom for every VM. That was wrong for these 18, see
PER-VM-VALUES-NEEDED.md for the field counts.

Changes in v3:
- fetch.py is version 3.1. It captures per VM, from /config and
  /status/current: cpu_type, scsi_hardware, on_boot, started,
  cdrom_file_id, cdrom_interface, disk file_format, replicate,
  iothread, NIC firewall. New CSV columns are appended at the
  end, old columns are unchanged. New flag --tfvars-v1plus writes
  a v1-plus tfvars file with all of those fields per VM.
- terraform/modules/vm/ now takes per-VM optional inputs for all
  of those fields, null means omit, never a guessed default.
  The hard-coded host, firewall true, qcow2, virtio-scsi-single
  and ubuntu24 cdrom are removed. The cdrom block is dynamic,
  only when cdrom_file_id is a real file_id, not null or "none".
- Root variables.tf and main.tf pass the per-VM fields through.
- Tests: 20 tests, OK, including 3 new per-VM field tests.
- No per-VM values were invented here. The 51 VM tfvars in this
  folder still has no per-VM fields, because no live fetch was
  run here. Vishal must re-run fetch.py v3.1 on his laptop and
  copy vms-v1plus.auto.tfvars into terraform/ before re-planning.
  Until then, plan will still show changes, because null fields
  let provider defaults apply. That is expected and visible,
  not hidden.
- One VM in the grep summary also differs on numa, hotplugged
  and queues. Those fields are not captured by fetch.py v3.1
  yet. See PER-VM-VALUES-NEEDED.md, do not guess that VM.

## v6, 2026-12-03, final 1 to change, VM 149 initialization

Plan v5 was 51 to import, 0 to add, 1 to change, 0 to destroy.
The 1 VM is 149 d-as-ap-coe-hrbr-8-205, Harbor registry. Grep:
~ initialization {, + datastore_id = "local-lvm". The v5
dynamic initialization block, upgrade false only, made the
provider default datastore_id to "local-lvm", which is not
live, so the plan wanted to add it. Fix in v6: the dynamic
initialization block is removed from
terraform/modules/vm/main.tf, and the VM resource has
lifecycle { ignore_changes = [initialization] }, with a
comment explaining why. Upstream later removed
initialization.upgrade because it cannot be reliably set (bpg
commit 2b7dd08), so ignoring it is the right call. With a
0-change plan, apply makes no VM change and never touches
initialization. initialization_upgrade is still captured by
fetch.py v3.3 into the CSV and the v1plus tfvars, for audit
only, documented as such in
terraform/modules/vm/variables.tf, passed through but
intentionally not used by the module. Do not re-add an
initialization block without re-checking the plan for VM 149
first. Description and hotplug for 149, cpu affinity for 131,
and cdrom "none" for 151 all matched in v5 and are unchanged
in v6. No fetch change in v6. No per-VM values invented here.
The 51 VM tfvars in this folder is still the old v1 file,
Vishal must re-fetch and copy vms-v1plus.auto.tfvars into
terraform/ before re-planning.

## v5, 2026-12-03, final 3 to change

Plan v4 was 51 to import, 0 to add, 3 to change, 0 to destroy.
The 3 VMs are 131, 149, 151, with full blocks pasted by Vishal.
- VM 131 p-as-k8-bpp-ctr2-10-10, K8s master2, prod: cpu affinity
  live "0,1", module null. Fix: fetch.py v3.3 captures cpu
  affinity per VM from /config key "affinity", module cpu block
  sets affinity, null means omit.
- VM 149 d-as-ap-coe-hrbr-8-205, Harbor registry: description
  live "Managed by Terraform.", module null, and an
  initialization block being removed, upgrade false, all other
  fields null. Fix: fetch.py v3.3 captures description per VM
  from /config key "description", and initialization upgrade
  per VM from /config key "ciupgrade", 0 false, 1 true,
  missing null. Module sets description and hotplug top level,
  and adds a dynamic initialization block with upgrade only
  when initialization_upgrade is not null. hotplug live
  "network,disk,usb" is also captured per VM from /config key
  "hotplug". The initialization choice is documented in
  modules/vm/main.tf: the block is a real live value, not a
  computed artifact, so it is declared, not ignored. Caveat:
  the provider schema for bpg/proxmox 0.125.0 says setting
  upgrade is only allowed for root@pam, and upstream later
  removed initialization.upgrade because it cannot be reliably
  set (bpg commit 2b7dd08). With a 0-change plan, apply makes
  no VM change and never tries to set it.
- VM 151 d-as-ap-coe-nbrd-10-93, NetBird: cdrom live file_id
  "none" on ide2, module omitted the block. Fix: file_id
  "none" is a real live value, not null. The module dynamic
  cdrom block now includes it. Null or empty still omits the
  block. fetch.py already wrote "none", only the module changed.
- New CSV columns, appended at the end: CPU Affinity, Hotplug,
  Initialization Upgrade. Description was already in the CSV.
- Tests: Ran 25 tests, OK, 3 new v5 tests. Terraform fmt exit 0,
  init succeeded, validate Success. Plan not run here, no
  credentials. No per-VM values invented for the 3 VMs here.
  The 51 VM tfvars in this folder is still the old v1 file,
  Vishal must re-fetch and copy vms-v1plus.auto.tfvars into
  terraform/ before re-planning.

## v4, 2026-12-03, 8 to change

- fetch.py v3.2: parse_onboot returns False for a missing onboot
  key, never None. Proxmox missing onboot is 0, provider default
  on_boot is true, so None caused the 4x false -> true diff.
- fetch.py v3.2: new per-VM fields cpu_numa (config "numa"),
  cpu_hotplugged (config "vcpus", provider cpu.hotplugged is
  PVE vcpus=N), nic_queues (net0 "queues" option). New CSV
  columns CPU NUMA, CPU Hotplugged, CPU VCPUs Raw, NIC Queues.
- parse_started checked for the same trap: missing status stays
  None, it is unknown, not stopped. No change to its logic.
- terraform/modules/vm: cpu block now sets numa and hotplugged,
  network_device now sets queues, all per-VM, null means omit.
  Root main.tf and variables.tf pass cpu_numa, cpu_hotplugged
  and nic_queues through.
- Tests: Ran 22 tests, OK, 2 new tests for missing onboot and
  for numa, hotplugged and queues. Terraform fmt exit 0, init
  succeeded, validate Success. Plan not run here, no credentials.
- Unresolved: 3 of the 8 VMs show no field in the aggregate
  grep. See PER-VM-VALUES-NEEDED.md for the per-VM diagnostic.
  No per-VM values invented for the 8 VMs here.
