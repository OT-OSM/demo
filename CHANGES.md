## v14, 2026-12-04, 3-site pack, S3 state, fetch.py 3.11

- terraform/ split into one folder per site: ashwathama,
  hercules, hanuman, each with main.tf, variables.tf,
  backend.tf and vms.auto.tfvars, sharing the unchanged
  modules/vm/. Old terraform/main.tf, terraform/variables.tf
  and terraform/vms.auto.tfvars removed, no duplicate
  Ashwathama config. Ashwathama tfvars is byte-identical to
  v13, sha256 40b79b3edfd32a998a741cc324bc57f271c2496ab5c95a4c4fb3fbf5ac2250c8.
- State is S3: bucket opstree-ldc-terraform-state, ap-south-1,
  versioning on, encryption on, block public access on, three
  state files, one per site, native S3 locking with
  use_lockfile = true, no DynamoDB. See S3-STATE.md.
- Hercules and Hanuman NOT YET FETCHED, empty placeholder
  tfvars, vms = {} and templates = {}. No Ashwathama VMs
  copied into them, no node names guessed.
- fetch.py 3.11: --site flag, per-site host, node, token env
  var and output paths. Hercules and Hanuman require --node.
- github-workflow/ci.yml: matrix over the three sites, site
  input on manual run, per-site plan summary, per-environment
  secrets. Update ci.yml in the repo with this copy, do NOT
  add a second workflow file.
- Tests: Ran 54 tests, OK, 4 new v14 --site tests, import
  block test now covers all three site folders.
- Validation, this machine, 2026-12-04: terraform fmt -check
  exit 0, terraform init -backend=false succeeded, terraform
  validate Success for all three site folders. Plan NOT run,
  no live Proxmox access from this machine, no S3 bucket
  check. No push, no apply.

# CHANGES.md: clean rebuild 2026-12-03, from the old packs

## v13.1, 2026-12-04, readable tfvars format, fetch.py 3.10

- Vishal asked for the tfvars file arranged in a good way, not
  single line. disks, network_devices and tags are now one item
  per line, one field per line inside each disk/NIC object, with
  the closing bracket on its own line. Values are identical,
  only whitespace changes. The uploaded v13 tfvars was
  reformatted the same way and verified value-identical with a
  parser comparison, 59 entries, 55 VMs plus 4 templates, all
  scalar fields, disks and tags match. File grew from 1657 to
  2784 lines, 71K to 74K. terraform fmt keeps the multi-line
  lists and only aligns the equals signs, verified 2026-12-04,
  fmt -check passes, init succeeded, validate Success.
  fetch.py 3.10 generates the readable format directly, so the
  next fetch does not overwrite the pretty file with single-line
  lists again. Run terraform fmt after a fetch, as before, it
  aligns the equals signs. Tests: Ran 50 tests, OK, plus 3 new
  pretty-format tests. Live total is 59, not 62: templates 103,
  106, 108 are not in the live Proxmox listing 2026-12-04, so
  the plan is 59 to import, 2 to change, 0 to destroy, the 2
  changes are memory only, VM 139 and VM 168, RAM override.

## v13, 2026-12-04, fix the v12 template plan, fetch.py 3.9

- The v12 local plan was 59 to import, 0 to add, 5 to change,
  0 to destroy, not the expected 62 to import, 2 to change.
  The 3 extra changes were templates 101, 125 and 127, all
  on_boot true -> false. Live Proxmox has onboot set on those
  3 templates, the other 4 have no onboot key, so False. The
  v12 module forced on_boot false and started false for every
  template, that was the bug, not the fetch: fetch.py already
  captures on_boot per template from /config with parse_onboot
  and started from /status/current with parse_started, and
  writes both into the templates map. No fetch logic changed
  in 3.9, only the version note. The module now uses the live
  on_boot and started values for templates, same as for VMs.
  A template with on_boot true does not start, template =
  true stops Proxmox starting it, and live started is false
  for all 7 templates, their status is stopped.
- The 59 import count, investigated in v13 by reading
  terraform/main.tf: the two for_each import blocks cover
  all 7 templates, one over var.vms and one over
  var.templates, 55 + 7 = 62 resources in total. 62 total,
  59 import and 5 change with 2 overlap (VM 139 and VM 168
  are imported and changed) means 3 resources were in change
  but not in import, which only happens when they are already
  in local state on the laptop. Check with terraform state
  list in terraform/ before planning, see IMPORT-62.md.
  Expected plan after the fix: 62 to import, 2 to change, or
  59 to import, 2 to change if those 3 templates are already
  in state. Do NOT apply v12.
- Tests: Ran 47 tests, OK, 3 new v13 tests for template
  on_boot live values (101, 125, 127 true, the other 4
  false), template started false for all 7, and the import
  block count (2 for_each import blocks covering 55 VMs and
  7 templates, 62 resources in total).

## v12, 2026-12-04, import 62, 55 VMs + 7 templates, fetch.py 3.8, RAM override

- Templates are imported now, 101, 103, 106, 108, 125, 127, 157,
  proven by the live fetch 2026-12-03. fetch.py 3.8 fetches them
  the same way as VMs, from /config and /status/current, per
  template, no guessed values, and writes them into a separate
  templates map in the tfvars files, never into the vms map.
  The v1plus file now carries both maps, vms and templates, one
  cp copies both into terraform/. The v1 legacy file stays VMs
  only. The module forces template = true, started = false,
  on_boot = false for the templates map, so Terraform manages
  them as templates and never tries to start them.
- RAM override, VM 139 and VM 168, from Vishal screenshots
  2026-12-04. VM 139 original white 2 GB, pending orange 4 GB.
  VM 168 original white 4 GB, pending orange 2 GB. Live /config
  holds the pending values, 139 is 4096 and 168 is 2048.
  RAM_OVERRIDE = {139: 2048, 168: 4096} writes the original
  values into tfvars. The CSV keeps RAM MB Live and RAM
  Override, and the summary records ram_overrides, so the
  override is visible. Remove it after those VMs restart, or
  the next apply sets RAM back to the original values.
- State is LOCAL for now, his decision 2026-12-04. No S3.
  terraform.tfstate lives on the runner VM after apply. If
  the runner VM is rebuilt or its workspace cleaned, state
  is lost and the import must be redone, so back up the state
  file after apply. Never commit it, .gitignore excludes it.
- The v1plus schema changes in v12: the file now has a
  templates map after the vms map. A v11 file still validates,
  templates defaults to an empty map, but the 7 templates are
  then not imported. Regenerate it with fetch.py 3.8.
- Expected plan: 62 to import, 0 to add, 2 to change (memory
  only, VM 139 and VM 168), 0 to destroy.
- Tests: Ran 44 tests, OK, 5 new v12 tests for all 7 live
  templates in the templates map, the RAM override for 139
  and 168 only, a multi-disk template still excluded as
  ambiguous, a template with no data disk excluded, and
  template started false.
- Terraform validation: fmt -check exit 0, init succeeded,
  validate Success, with a synthetic 55 VM + 7 template
  tfvars file built by fetch.py 3.8, and with the v11 file
  (55 VMs, no templates map). Provider schema check on
  bpg/proxmox 0.125.0: template is a bool attribute.

## v11, 2026-12-04, import 55 VMs, fetch.py 3.7, VM 100 memory ignore

- Do NOT apply v10. v10 plan 2026-12-04: 55 to import, 0 to add,
  1 to change, 0 to destroy. VM 100 only, a + memory block,
  dedicated 512, floating 0, keep_hugepages false, shared 0.
  No other diffs. Live /config for VM 100, curl 2026-12-04, has
  only "memory": "512" and "agent": "1", no balloon key, no bios
  key, no machine key. CSV and tfvars both say RAM 512. The
  value is correct, the provider import did not populate the
  memory block in state for this VM.
- fetch.py 3.7: writes memory_ignore per VM into the v1plus
  tfvars and the config CSV. True only for VM 100, false for
  every other VM, never guessed. Summary prints the memory
  ignore list, expected [100].
- Module: memory is now a dynamic block, declared only when
  memory_ignore is false. For VM 100 the block is omitted and
  live RAM 512 stays untouched. For the other 54 VMs the block
  is declared exactly as before, so RAM drift is still visible.
  A lifecycle ignore_changes on memory cannot be conditional
  per VM in Terraform, so the dynamic block is used instead.
  No blanket ignore_changes = [memory] anywhere.
- To change VM 100 RAM later, remove VM 100 from
  MEMORY_IGNORE_VM_IDS in fetch.py first, regenerate tfvars,
  and re-check the plan.
- The v1plus schema changes in v11: memory_ignore is added
  per VM. A v10 v1plus tfvars does NOT fit the v11 module,
  regenerate it.
- Tests: Ran 39 tests, OK, 2 new v11 tests for VM 100
  memory_ignore true only, and VM 109 and VM 118
  memory_ignore false.

## v10, 2026-12-04, import 55 VMs, fetch.py 3.6, disk backup and agent

- Do NOT apply v9. v9 plan 2026-12-04: 55 to import, 0 to add,
  2 to change, 0 to destroy. VM 100: disk scsi1 backup
  false -> true, plus a + memory block, dedicated 512,
  floating 0, keep_hugepages false, shared 0. VM 118: a
  + agent block, enabled true, timeout 15m, trim false,
  type virtio. No other diffs, bios and disk sizes matched.
- fetch.py 3.6: writes disk backup per disk into the v1plus
  tfvars disks list, backup=0 is false, backup=1 is true,
  missing is null, never guessed. VM 100 scsi1 live is
  backup=0, from the Proxmox screenshot 2026-12-04, scsi0
  has no backup key. Writes agent_enabled per VM: /config
  key "agent" 1 or enabled=1 is true, 0 or enabled=0 is
  false, missing is null, never forced true. parse_agent
  now handles enabled=1, enabled=0 and 1 with extra options.
  Disks CSV gains a Backup column. The v1plus schema changes:
  disks entries gain backup, agent_enabled is added per VM.
- Module: dynamic disk block sets backup = disk.value.backup,
  null means omit it. Agent block is now dynamic, only when
  agent_enabled is true, with enabled true, timeout 15m,
  trim false, type virtio, as before when enabled. When
  agent_enabled is null or false, the block is omitted
  entirely, it is not set to false. Root variables.tf and
  main.tf pass agent_enabled and disk backup through.
- Memory capture is NOT changed in v10. VM 100 memory_mb is
  already 512, matching the screenshot, so the + memory
  block is not explained by the tfvars values alone. If it
  persists in the v10 plan, paste the full VM 100 block and
  the qm config 100 memory, balloon and agent lines, see
  IMPORT-55.md. Do not guess a balloon or floating value.
- Tests: Ran 37 tests, OK, 4 new v10 tests for VM 100 scsi1
  backup false with scsi0 backup null, VM 118 agent disabled
  with disks backup true, agent missing is null not forced
  true, and VM 100 memory still 512.
- No live fetch or live plan was run here, this machine
  cannot reach Proxmox. The 55 VM clean plan must be proved
  on the laptop, see IMPORT-55.md.

## v9, 2026-12-04, import 55 VMs, fetch.py 3.5, all disks and bios

- Do NOT apply v8. v8 plan 2026-12-04: 55 to import, 0 to add,
  4 to change, 0 to destroy. VM 100 scsi1 700 GB removed,
  VM 118 bios ovmf -> seabios plus scsi1 50 GB and scsi2 50 GB
  removed, VM 146 scsi1 50 GB removed, VM 160 scsi1 50 GB removed.
- fetch.py 3.5: writes ALL data disks per VM into the v1plus
  tfvars as a disks list, captures bios per VM from /config
  key "bios" (VM 118 ovmf, VM 100 seabios, missing is null),
  adds a Disks column to the config CSV (BIOS column already
  existed). PRIMARY_DISK override unchanged, it still decides
  the primary for the legacy v1 file only. The v1plus schema
  changes: disk_gb, datastore_id, file_format, replicate and
  iothread are replaced by the disks list, bios is added.
- Module: dynamic disk block over var.disks, one block per
  live data disk, bios = var.bios, no lifecycle ignore_changes
  on disk. Root variables.tf and main.tf updated to the v9
  schema, disks list plus bios, single-disk fields removed.
- No terraform/vms.auto.tfvars shipped in v9, the v8 file was
  the old 51 VM single-disk schema and does not fit the v9
  module. Regenerate it on the laptop with fetch.py 3.5, see
  IMPORT-55.md. Workflow comment fixed, second disks are now
  in Terraform, they are not excluded.
- Tests: Ran 33 tests, OK, 4 new v9 tests for VM 118 bios
  ovmf with 3 disks, VM 100 bios seabios with 30 and 700 GB
  disks, VM 146 and 160 with scsi0 and scsi1 50 GB, and
  missing bios is null, not guessed.
- No live fetch or live plan was run here, this machine
  cannot reach Proxmox. The 55 VM clean plan must be proved
  on the laptop, see IMPORT-55.md.

## v8, 2026-12-04, import 55 VMs, fetch.py 3.4

- fetch.py 3.4, PRIMARY_DISK override: {"100": "scsi0",
  "118": "scsi0", "146": "scsi0", "160": "scsi0"}, confirmed
  by Vishal 2026-12-03. VM 100 main 30 GB, backup 700 GB.
  VM 118, 146, 160 OS on scsi0. Interface only is fixed,
  size, datastore and format come from the live fetch.
  Multi-disk VM in the map is included with primary scsi0,
  second disk NOT in Terraform, warning in the run summary.
  Multi-disk VM not in the map is still excluded as ambiguous.
- New file IMPORT-55.md, with the from-the-beginning laptop
  commands, the expected 55 to import, 0 to change plan, and
  the GitHub checklist after the local plan is clean.
- Workflow renamed to Ashwathama 55 VMs, in
  .github/workflows/terraform-plan.yml and in the copy at
  github-workflow/terraform-plan.yml for the GitHub web UI.
  terraform/main.tf comments updated from 51 to 55 VMs.
- Tests: Ran 29 tests, OK, 4 new primary-disk tests, for
  VM 100 primary 30 GB with a 700 GB second disk, for
  VM 118, 146, 160 OS on scsi0, for the override map, and
  for an unknown multi-disk VM still excluded.
- No live fetch or live plan was run here, this machine
  cannot reach Proxmox. The 55 VM plan must be proved on
  the laptop, see IMPORT-55.md.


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
