# v14 note, 2026-12-04, 3-site pack, S3 state

- The single terraform/ module moved to terraform/ashwathama/.
  All commands below that say `cd terraform` now say
  `cd terraform/ashwathama`. The tfvars copy step below is
  unchanged in content: the Ashwathama tfvars is byte-identical
  to v13, sha256 40b79b3edfd32a998a741cc324bc57f271c2496ab5c95a4c4fb3fbf5ac2250c8.
- State is S3 now, not local. Create the bucket first, see
  S3-STATE.md, then run `terraform init` in
  terraform/ashwathama. If a local terraform.tfstate exists
  from v12 or v13, run `terraform init -migrate-state` once
  instead, and answer yes to copy it to S3. If there is no
  local state file, plain init is correct, the plan imports
  the VMs into the fresh S3 state.
- For a local fmt and validate check only, before the bucket
  exists, use `terraform init -backend=false`, then
  `terraform validate`. That does not read or write state.
- Hercules and Hanuman are NOT YET FETCHED. Do not run the
  commands below for those sites until fetch.py --site <site>
  --node <node> has filled in their vms.auto.tfvars.
- Lines below that say state is LOCAL describe v13, they are
  superseded by S3 in v14. The rest of the v13 runbook below
  still applies, with `cd terraform` read as
  `cd terraform/ashwathama`.
- The GitHub checklist at the end is updated for v14: push
  the three site folders, the shared modules/vm/, S3-STATE.md,
  fetch.py 3.11, and the new matrix ci.yml. See GITHUB.md.

# IMPORT-62.md: Ashwathama import, 55 VMs + 7 templates, fetch.py 3.9, v13

## What changed in v13, and why, do NOT apply v12

- The v12 local plan was 59 to import, 0 to add, 5 to change,
  0 to destroy, not the expected 62 to import, 2 to change.
  The 3 extra changes were templates 101, 125 and 127, all
  on_boot true -> false. Live Proxmox has onboot set on those
  3 templates, the other 4 templates have no onboot key, so
  False. The v12 module forced on_boot false and started
  false for every template, that was the bug, not the fetch:
  fetch.py already captures on_boot per template from /config
  and started from /status/current, same as for VMs, and
  writes both into the templates map. v13 removes the force,
  the module now uses the live on_boot and started values
  per template. A template with on_boot true does not start,
  template = true stops Proxmox starting it, and live
  started is false for all 7 templates, their status is
  stopped. No fetch logic changed in 3.9, only the version
  note and comments.
- The 59 import count, investigated in v13 by reading
  terraform/main.tf: the two for_each import blocks cover
  all 7 templates, one over var.vms and one over
  var.templates, 55 + 7 = 62 resources in total. 62 total,
  59 import and 5 change with 2 overlap (VM 139 and VM 168
  are imported and changed) means 3 resources were in change
  but not in import, which only happens when they are already
  in local state on the laptop. Before planning in v13, run
  ls -l terraform.tfstate and terraform state list in
  terraform/. If a state file lists module.template["101"],
  module.template["125"] and module.template["127"], those
  3 are already in state, and the expected plan is 59 to
  import, 2 to change. If there is no state file, the
  expected plan is 62 to import, 2 to change. Either way the
  only 2 changes must be memory only, VM 139 and VM 168.
  Paste the terraform state list output back with the plan.
- Tests: Ran 47 tests, OK, 3 new v13 tests for template
  on_boot live values (101, 125, 127 true, the other 4
  false), template started false for all 7, and the import
  block count (2 for_each import blocks covering 55 VMs and
  7 templates, 62 resources in total).

## What changed in v12, and why

- v11 plan, 2026-12-04, after the RAM fix: 55 to import, 0 to add,
  2 to change, 0 to destroy. The 2 changes are memory only, VM 139
  and VM 168, see the RAM override below. No other diffs.
- Templates are no longer excluded. The 7 templates proven by the
  live fetch 2026-12-03, 101, 103, 106, 108, 125, 127, 157, are
  now imported as templates. They are fetched the same way as VMs,
  from /config and /status/current, per template, no guessed values,
  and written into a separate "templates" map in the tfvars files,
  never into the "vms" map. A template in the vms map would make
  Terraform try to start it as a regular VM. The module forces
  template = true, started = false, on_boot = false for the
  templates map. Terraform then manages them as templates, never
  tries to start them, and never deletes them as unmanaged VMs.
  New VMs can be cloned from them later, and the clone will be
  tracked. A template left out of both maps is invisible to
  Terraform.
- RAM override, VM 139 and VM 168, from Vishal screenshots
  2026-12-04. VM 139: original white 2 GB, pending orange 4 GB.
  VM 168: original white 4 GB, pending orange 2 GB. Live /config
  already holds the pending values, 139 is 4096 and 168 is 2048,
  because the change was made in Proxmox but the VMs were not
  restarted. fetch.py 3.8 has RAM_OVERRIDE = {139: 2048, 168: 4096},
  the original white values, and writes the override into tfvars,
  not the live config value. The config CSV keeps both: RAM MB is
  the tfvars value, RAM MB Live is the live config value, RAM
  Override is true only for those two VMs. The summary records
  ram_overrides with live and tfvars values, so the override is
  visible, not hidden. If the VMs are restarted, the pending values
  apply, and the override must be removed from fetch.py first, or
  the next apply will set RAM back to the original values.
  The plan shows 2 changes for these two VMs, memory only, because
  live config still has the pending values. That is correct
  behaviour, not a bug.
- State is LOCAL for now, his decision 2026-12-04. S3 is not set
  up. terraform.tfstate will live on the runner VM after apply,
  in terraform/terraform.tfstate. If that runner VM is rebuilt or
  its workspace is cleaned, state is lost and the import must be
  redone, so keep a backup copy of terraform.tfstate somewhere
  safe after apply. Do not delete it. Do not commit it to GitHub,
  .gitignore already excludes *.tfstate.
- The v1plus schema changes in v12: the file now carries two maps,
  vms = {...} and templates = {...}, with the same field set. One
  cp copies both into terraform/. A v11 v1plus tfvars has no
  templates map, it still validates, because templates defaults
  to an empty map, but the 7 templates are then not imported.
  Regenerate it with fetch.py 3.8.
- Tests: Ran 44 tests, OK, 5 new v12 tests for all 7 live templates
  in the templates map, the RAM override for 139 and 168 only,
  a multi-disk template still excluded as ambiguous, a template
  with no data disk excluded, and template started false.

## What changed in v11, and why v10 must NOT be applied

- v10 plan, 2026-12-04: 55 to import, 0 to add, 1 to change,
  0 to destroy. The 1 change was VM 100 only, only a
  + memory block, dedicated 512, floating 0, keep_hugepages
  false, shared 0. Backup and agent are fixed, bios and disks
  match, no other diffs. The 403 lines at the end of the plan
  are expected VM.Monitor warnings, ignore them.
- Live config for VM 100, curl 2026-12-04, /nodes/op-srv-01/
  qemu/100/config, grep memory, balloon, agent, bios, machine:
  only "agent": "1" and "memory": "512", plus an smbios1 uuid.
  No balloon key, no bios key, no machine key. CSV row for
  VM 100: RAM MB 512, Agent Enabled True, BIOS blank, Machine
  blank. tfvars for VM 100: memory_mb 512. The value 512 is
  correct in live, in the CSV and in tfvars. The provider
  import did not populate the memory block in state for this
  VM, so Terraform wants to add a block that is already live.
- fetch.py 3.7 writes memory_ignore per VM into the v1plus
  tfvars and the config CSV. It is true only for VM 100,
  false for every other VM, never guessed, never copied.
  The module declares the memory block only when
  memory_ignore is false, using a dynamic memory block.
  For VM 100 the block is omitted and live RAM 512 stays
  untouched. For the other 54 VMs the block is declared
  exactly as before, so RAM drift is still visible in plan.
  A lifecycle ignore_changes on memory cannot be
  conditional per VM in Terraform, the block arguments must
  be literal, so the dynamic block is used instead. There is
  NO blanket ignore_changes = [memory] in the module, that
  would hide real RAM drift for all 55 VMs.
- To change VM 100 RAM later, remove VM 100 from
  MEMORY_IGNORE_VM_IDS in fetch.py first, regenerate tfvars,
  and re-check the plan, or the RAM change will not apply.
- The v1plus schema changes in v11: memory_ignore is added
  per VM. A v10 v1plus tfvars does NOT fit the v11 module,
  regenerate it.
- Tests: Ran 39 tests, OK, 2 new v11 tests for VM 100
  memory_ignore true only, and VM 109 and VM 118
  memory_ignore false.

## Run this first, on the laptop, from the beginning

Vishal deletes ~/Desktop/ldc between versions, including .venv.
So start clean every time, do not reuse an old folder.

```
cd ~/Desktop/ldc
unzip ldc-clean-2026-12-03-v13.zip
cd ldc-clean-2026-12-03-v13
/usr/bin/python3 -m venv .venv
source .venv/bin/activate
pip install requests
export PVE_TOKEN_ASHWATHAMA='vishal@pam!vishal_read_only=<fresh secret>'
```

Use single quotes around the export value. Double quotes break
on the ! in the token, bash reports event not found. Never paste
the secret in chat. Use a fresh read-only token, role PVEAuditor,
Privilege Separation Yes.

## Fetch, live, on the laptop

```
python3 fetch.py --host ashwathama.opstree.net --node op-srv-01 --out out/ashwathama_vms_config.csv --tfvars vms.auto.tfvars --tfvars-v1 vms-v1.auto.tfvars --tfvars-v1plus vms-v1plus.auto.tfvars --inventory-out out/ashwathama_vms_inventory.csv
```

Check the summary it prints, then check the counts:

```
grep -c cpu_type vms-v1plus.auto.tfvars
grep -c 'interface = "scsi1"' vms-v1plus.auto.tfvars
grep -c 'bios = "ovmf"' vms-v1plus.auto.tfvars
grep -c 'backup = false' vms-v1plus.auto.tfvars
grep -c 'memory_ignore = true' vms-v1plus.auto.tfvars
grep -c 'memory_ignore = false' vms-v1plus.auto.tfvars
grep -c 'template = true' vms.auto.tfvars
python3 -c "import json; print(json.load(open('out/fetch_summary.json'))['ram_overrides'])"
```

Expected: cpu_type 62 (55 VMs + 7 templates), scsi1 4 times
(VM 100, 118, 146, 160), bios ovmf 1 time (VM 118), backup
false at least 1 time (VM 100 scsi1), memory_ignore true exactly
1 time (VM 100), memory_ignore false 61 times, template = true
7 times in vms.auto.tfvars (the v2 file), never in
vms-v1plus.auto.tfvars (the v1plus entries have no template
field, the module call forces it). The fetch summary must say
Requested 62, fetched 62, failed 0, templates in tfvars
[101, 103, 106, 108, 125, 127, 157], primary_disk_overrides
[100, 118, 146, 160], memory_ignore [100], and RAM override
lines for VM 139 (live 4096, tfvars 2048) and VM 168
(live 2048, tfvars 4096). If cpu_type is 55, the fetch did
not run in v12, or the 7 templates were excluded again.
Check out/ashwathama_vms_disks.csv for the 4 multi-disk VMs.

## Copy the fresh tfvars into terraform, then plan

No terraform/vms.auto.tfvars is shipped in this zip on purpose.
The v11 file has no templates map. The fetch above creates the
fresh file, copy it in with the cp step below. One cp copies
both maps, vms and templates, into terraform/. Do NOT reuse a
v11 tfvars file.

```
cp vms-v1plus.auto.tfvars terraform/vms.auto.tfvars
cd terraform
export TF_VAR_proxmox_endpoint='https://192.168.10.211:8006/api2/json'
export TF_VAR_proxmox_api_token='vishal@pam!vishal_read_only=<fresh secret>'
terraform fmt
terraform fmt -check -recursive
terraform init
terraform validate
ls -l terraform.tfstate 2>/dev/null; terraform state list 2>/dev/null
terraform plan -no-color > /tmp/plan62.txt 2>&1; grep -n "Plan:" /tmp/plan62.txt
```

Check the state list before the plan: the v12 plan said 59
to import, not 62, which means 3 resources were already in
local state. If terraform state list shows
module.template["101"], module.template["125"] and
module.template["127"], those 3 are already in state and the
expected plan is 59 to import, 2 to change. If there is no
state file at all, the expected plan is 62 to import, 2 to
change. Paste the state list output back with the plan.

terraform fmt first, without -check, aligns the fresh fetch
output. fetch.py writes single spaces, terraform fmt aligns
the equals signs. The pipeline runs fmt -check on the repo,
and the repo tfvars is already formatted, so it passes there.
No -var-file flag, vms.auto.tfvars auto-loads, and it carries
both the vms map and the templates map.

## Expected result

```
Plan: 62 to import, 0 to add, 2 to change, 0 to destroy.
```

or, if the 3 templates 101, 125 and 127 are already in local
state from the v12 run, as the v12 plan count suggests:

```
Plan: 59 to import, 0 to add, 2 to change, 0 to destroy.
```

The 2 changes are memory only, VM 139 (4096 to 2048) and
VM 168 (2048 to 4096), the RAM override, original white values.
If the plan shows any other change, especially a disk change,
a disk removal, a bios change, a backup change, an agent
change, a memory change on VM 100, or any template with
on_boot false, do NOT apply. Paste back the fetch summary
line, the plan summary line, and the full diff for those VMs.
Run this to list just the changed lines:
grep -n "~ \|->" /tmp/plan62.txt | head -100
If the VM 100 + memory block persists in the v13 plan,
also paste the full VM 100 block from /tmp/plan62.txt and
the memory_ignore line for VM 100 from vms-v1plus.auto.tfvars.
Do NOT guess a balloon or floating value to make the
block go away.

The VM.Monitor 403 warnings are warning only, plan still
completes. Do not widen the token to fix a warning.

## Paste back, after the plan

1. The fetch summary line: Requested, fetched, failed,
   excluded, templates, templates in tfvars, and the
   primary_disk_overrides, memory_ignore and RAM override lines.
2. The terraform state list output, before the plan, see above.
3. The plan summary line: 62 to import, 0 to add, 2 to change,
   0 to destroy, or 59 to import, 2 to change if the 3 templates
   are already in state, or the actual counts if different.
4. Any diff for VM 100, 118, 146, 160, 139 or 168, or any
   template, if there is one.
5. The grep counts from above: cpu_type, scsi1, bios ovmf,
   backup false, memory_ignore true, memory_ignore false,
   template = true.
6. If the VM 100 memory block persists, the full VM 100
   block and the memory_ignore line for VM 100 from
   vms-v1plus.auto.tfvars, see the v11 section above.

## Apply, only after the plan is as expected

This workflow is still plan only in GitHub. Apply runs on the
laptop or on the runner, only after Vishal says yes, and only
after the plan above is seen. Apply writes state only, plus
the 2 memory changes on VM 139 and VM 168. No VM is created,
no VM is destroyed, no disk is touched. After apply, back up
terraform.tfstate immediately, it is local state, see the
warning at the top. Then run plan again, expected:
0 to import, 0 to add, 0 to change, 0 to destroy.
That second clean plan is the proof the import is complete.
From then on, manage everything from Terraform only: no VM
changes in the Proxmox UI, only tfvars, plan, apply. If
someone changes a VM in the UI, the next plan shows drift.

## What is still not in this import

- Storage used inside the OS is blank and not in tfvars.
  disk_gb is allocated size only. Proxmox API returns disk 0,
  the read-only token cannot read inside-VM usage.
- op-pvx2 is down on purpose, ignore it, this export is
  op-srv-01 only.
- RAM override for VM 139 and VM 168 must be removed from
  fetch.py after those VMs are restarted, or the next apply
  will set RAM back to the original values. See the v12
  section at the top of this file.
- Hercules and Hanuman are not in this import at all. Same
  fetch, same module, new environment, only on Vishal say-so.

## Checklist for GitHub, after the local plan is clean

1. Push only these changed files to vishuops0210/demo,
   branch main: fetch.py v3.9, terraform/modules/vm/main.tf,
   terraform/modules/vm/variables.tf, terraform/main.tf,
   terraform/variables.tf, and the regenerated
   terraform/vms.auto.tfvars with 55 VMs and 7 templates in
   the v13 schema. Do not push the whole v13 folder, the repo
   is minimal only, docs, data, scripts and tests were removed
   from GitHub on purpose.
2. Update .github/workflows/ci.yml in the repo with the copy
   in this pack at github-workflow/ci.yml. ci.yml IS the live
   plan workflow in the repo, do NOT add a second workflow
   file called terraform-plan.yml, that would run the plan
   twice. The pack copy is updated for 62, checkout@v5,
   setup-terraform@v4, terraform_wrapper false, with the
   Check Terraform step and the plan summary step.
3. GitHub Secrets stay in the Ashwathama environment:
   PROXMOX_ENDPOINT is https://192.168.10.211:8006/api2/json,
   and PROXMOX_API_TOKEN is a fresh read-only token. Never in
   code, never in chat.
4. State is LOCAL for now, his decision 2026-12-04, see the
   warning at the top. Back up terraform.tfstate after apply.
