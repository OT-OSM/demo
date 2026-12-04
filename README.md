## v14, 2026-12-04, 3-site pack, S3 state, fetch.py 3.11

Three separate Proxmox clusters, not dev, staging and prod:
Ashwathama 192.168.10.211, Hercules 192.168.10.212, Hanuman
192.168.10.213. Plain Terraform, no Terragrunt.

What changed from v13:

- terraform/ is now one folder per site: terraform/ashwathama/,
  terraform/hercules/, terraform/hanuman/, each with main.tf,
  variables.tf, backend.tf and vms.auto.tfvars, sharing the
  unchanged terraform/modules/vm/. The old single
  terraform/main.tf, terraform/variables.tf and
  terraform/vms.auto.tfvars are gone, there is no duplicate
  Ashwathama config anywhere. terraform fmt, init and validate
  now run per site folder, see below.
- Ashwathama is unchanged in content: the same pretty v13
  tfvars, 59 entries, 55 VMs plus 4 templates, sha256
  40b79b3edfd32a998a741cc324bc57f271c2496ab5c95a4c4fb3fbf5ac2250c8,
  same module, same RAM override for VM 139 and VM 168, same
  memory_ignore for VM 100 only. Expected plan is still 59 to
  import, 2 to change (memory only), 0 to destroy.
- Hercules and Hanuman are NOT YET FETCHED. Their
  vms.auto.tfvars files are empty placeholders, vms = {} and
  templates = {}, clearly marked, with the fetch command in
  the file header. Do NOT copy Ashwathama VMs into them. Their
  folders validate and plan zero resources until fetched.
- State is S3 now, his decision 2026-12-04. One bucket,
  opstree-ldc-terraform-state, region ap-south-1, versioning
  on, encryption on, block public access on. Three state files:
  ashwathama/terraform.tfstate, hercules/terraform.tfstate,
  hanuman/terraform.tfstate. No DynamoDB lock table, native S3
  locking, use_lockfile = true, Terraform 1.16.1. The bucket
  must exist before the first plain terraform init, or init
  fails. For a local fmt and validate check only, use
  terraform init -backend=false, which does not touch S3.
  See S3-STATE.md for the bucket commands and the
  init -migrate-state steps for the Ashwathama local state.
- fetch.py 3.11 adds --site ashwathama | hercules | hanuman.
  It picks host, node, token env var and output paths per
  site instead of hardcoding Ashwathama only. Hercules and
  Hanuman need --node, their node names are unknown and are
  never guessed, fetch.py exits with an error without it.
  No --site means ashwathama, so old commands keep working.
- The plan workflow in github-workflow/ci.yml is now a
  matrix over the three sites, with a workflow_dispatch
  site input (all, ashwathama, hercules, hanuman) and a
  per-site plan summary step. Secrets are per GitHub
  environment, Ashwathama, Hercules and Hanuman each hold
  their own PROXMOX_ENDPOINT and PROXMOX_API_TOKEN.
- Tests: Ran 54 tests, OK, 4 new v14 --site tests, plus the
  import-block test now checks all three site folders and
  asserts the old terraform/main.tf is gone.

How to run the Terraform plan, per site, on the laptop:

```
cd terraform/ashwathama
export TF_VAR_proxmox_endpoint='https://192.168.10.211:8006/api2/json'
export TF_VAR_proxmox_api_token='vishal@pam!vishal_read_only=<fresh secret>'
terraform init
terraform fmt -check -recursive
terraform validate
terraform plan -no-color
```

No -var-file flag, vms.auto.tfvars auto-loads. Expected
Ashwathama plan: 59 to import, 0 to add, 2 to change,
0 to destroy. Hercules and Hanuman plan 0 everywhere
until fetched. Do NOT apply.

How to fetch Hercules or Hanuman, after the node name is
discovered in the Proxmox UI for that cluster:

```
export PVE_TOKEN_HERCULES='vishal@pam!token=<secret>'
python3 fetch.py --site hercules --node <node name> --tfvars-v1plus hercules-v1plus.auto.tfvars
cp hercules-v1plus.auto.tfvars terraform/hercules/vms.auto.tfvars
cd terraform/hercules
terraform fmt
terraform init
terraform validate
terraform plan -no-color
```

Same for Hanuman with PVE_TOKEN_HANUMAN and --site hanuman.
Never paste a token in chat, use a fresh read-only token,
role PVEAuditor, Privilege Separation Yes.

## v13.1, 2026-12-04, readable tfvars format, fetch.py 3.10

The tfvars file is now readable: disks, network_devices and tags
are one item per line, one field per line inside each disk/NIC
object, closing bracket on its own line, instead of one long
single line. Values are identical, only whitespace changes,
verified value-identical, 59 entries, 55 VMs plus 4 templates.
terraform fmt keeps the multi-line lists and only aligns the
equals signs, fmt -check passes, validate Success. fetch.py 3.10
generates this format directly, so the next fetch does not
overwrite it with single-line lists again. Run terraform fmt
after a fetch, as before. Live total is 59, templates 103, 106,
108 are not in the live listing 2026-12-04, plan 59 to import,
2 to change, 0 to destroy, memory only for VM 139 and VM 168.

## v13, 2026-12-04, fix the v12 template plan, fetch.py 3.9

The v12 local plan was 59 to import, 0 to add, 5 to change,
0 to destroy, not the expected 62 to import, 2 to change.
The 3 extra changes were templates 101, 125 and 127, all
on_boot true -> false. Live Proxmox has onboot set on those
3 templates, the other 4 have no onboot key, so False. The
v12 module forced on_boot false and started false for every
template, that was the bug. v13 removes the force: the module
now uses the live on_boot and started values per template,
same as for VMs. fetch.py already captured both per template,
no fetch logic changed in 3.9. A template with on_boot true
does not start, template = true stops Proxmox starting it,
and live started is false for all 7 templates.
The 59 import count is also explained in IMPORT-62.md: the
import blocks in terraform/main.tf cover all 7 templates,
verified by reading main.tf in v13, so the 3 templates must
already have been in local state on the laptop. Check with
terraform state list before planning. Expected plan after
the fix: 62 to import, 0 to add, 2 to change (memory only,
VM 139 and VM 168), 0 to destroy, or 59 to import, 2 to
change if those 3 templates are already in state. Do NOT
apply v12. Read IMPORT-62.md first.

## v12, 2026-12-04, import 62, 55 VMs + 7 templates, fetch.py 3.8, RAM override

Templates are now imported, 101, 103, 106, 108, 125, 127, 157,
as templates, never as regular VMs. fetch.py 3.8 writes them
into a separate templates map in the tfvars files, and the
module forces template = true, started = false, on_boot = false
for that map. RAM override for VM 139 (2048 MB) and VM 168
(4096 MB), original white values from the screenshots
2026-12-04, live config holds the pending orange values.
State is LOCAL for now, his decision 2026-12-04, back up
terraform.tfstate after apply, it lives on the runner VM.
Expected plan: 62 to import, 0 to add, 2 to change (memory
only, VM 139 and VM 168), 0 to destroy. No
terraform/vms.auto.tfvars is shipped in this zip, see
IMPORT-62.md. Read IMPORT-62.md first. It has the
from-the-beginning commands for the laptop, the expected 62
to import, 2 to change plan, and the grep counts to check:
cpu_type 62, scsi1 4, bios ovmf 1, backup false at least 1,
memory_ignore true 1, memory_ignore false 61, template = true
7 in the v2 file.

## v11, 2026-12-04, import 55 VMs, fetch.py 3.7, VM 100 memory ignore

Do NOT apply v10. Its plan was 55 to import, 1 to change: VM 100
only, a + memory block, dedicated 512. Live /config for VM 100
has only memory 512 and agent 1, no balloon, bios or machine
keys, so the value is correct and the provider import did not
populate the memory block in state. v11 writes memory_ignore
true only for VM 100, false for the other 54 VMs, and the module
declares the memory block only when memory_ignore is false,
using a dynamic memory block. There is no blanket
ignore_changes on memory. To change VM 100 RAM later, remove
VM 100 from MEMORY_IGNORE_VM_IDS in fetch.py first. The v1plus
schema changes: memory_ignore is added per VM. A v10 tfvars does
not fit the v11 module, regenerate it on the laptop. No
terraform/vms.auto.tfvars is shipped in this zip, see
IMPORT-55.md. Read IMPORT-55.md first. It has the
from-the-beginning commands for the laptop, the expected 55
to import, 0 to change plan, and the grep counts to check:

## v10, 2026-12-04, import 55 VMs, fetch.py 3.6, disk backup and agent

Do NOT apply v9. Its plan was 55 to import, 2 to change: VM 100
disk scsi1 backup false -> true, plus a + memory block,
dedicated 512, and VM 118 a + agent block, enabled true.
v10 fixes both proven causes: fetch.py 3.6 writes disk backup
per disk, backup=0 is false, backup=1 is true, missing is null,
and writes agent_enabled per VM, 1 is true, 0 is false, missing
is null. The module sets backup in the dynamic disk block and
declares the agent block only when agent_enabled is true.
The v1plus schema changes: disks entries gain backup,
agent_enabled is added per VM. A v9 tfvars does not fit the
v10 module, regenerate it on the laptop. Memory capture is
NOT changed in v10: VM 100 memory_mb is already 512, matching
the screenshot, so the + memory block is not explained by the
tfvars values alone, see IMPORT-55.md. No
terraform/vms.auto.tfvars is shipped in this zip, see
IMPORT-55.md. Read IMPORT-55.md first. It has the
from-the-beginning commands for the laptop, the expected 55
to import, 0 to change plan, and the grep counts to check:
cpu_type 55, scsi1 4, bios ovmf 1, backup false at least 1,
agent_enabled false at least 1 or null for VMs with no agent key.
Tests: Ran 37 tests, OK.

## v9, 2026-12-04, import 55 VMs, fetch.py 3.5, all disks and bios

Do NOT apply v8. Its plan was 55 to import, 4 to change: it wanted
to delete VM 100 scsi1 700 GB, VM 118 scsi1 50 GB and scsi2 50 GB,
VM 146 scsi1 50 GB, VM 160 scsi1 50 GB, and it wanted VM 118 bios
ovmf -> seabios. v9 fixes both: fetch.py 3.5 writes every data disk
per VM into the v1plus tfvars as a disks list, and captures bios
per VM from /config, VM 118 live is ovmf, VM 100 live is seabios,
missing means null. The module uses a dynamic disk block over
var.disks and sets bios = var.bios, with no ignore_changes on disk.
The v1plus schema changes: disk_gb, datastore_id, file_format,
replicate and iothread are replaced by the disks list, bios is added.
A v8 tfvars does not fit the v9 module, regenerate it on the laptop.
No terraform/vms.auto.tfvars is shipped in this zip, see IMPORT-55.md.
Read IMPORT-55.md first. It has the from-the-beginning commands
for the laptop, the expected 55 to import, 0 to change plan, and
the grep counts to check: cpu_type 55, scsi1 4, bios ovmf 1.
Tests: Ran 33 tests, OK.

## v8, 2026-12-04, import 55 VMs, fetch.py 3.4

Read IMPORT-55.md first. It has the from-the-beginning commands
for the laptop, the expected 55 to import, 0 to change plan, and
the GitHub checklist after the local plan is clean.

- fetch.py 3.4 adds PRIMARY_DISK: VM 100, 118, 146, 160 use
  scsi0 as primary disk, confirmed by Vishal 2026-12-03. VM 100
  main disk is 30 GB, the other disk is 700 GB backup. VM 118,
  146 and 160 have the OS on scsi0. Size, datastore and format
  come from the live fetch, never hardcoded. Second disk is NOT
  in Terraform, all disks are in the disks CSV.
- Scope is 55 VMs, not 51. Templates 101, 103, 106, 108,
  125, 127, 157 stay excluded. A multi-disk VM not in the
  override map is still excluded as ambiguous.
- Tests: Ran 29 tests, OK, 4 new primary-disk tests.
- The terraform/vms.auto.tfvars in this pack is still the old
  51 VM file. Do NOT plan on it. Regenerate it on the laptop
  with fetch.py 3.4 and copy vms-v1plus.auto.tfvars over it,
  see IMPORT-55.md.

## v7, 2026-12-03, GitHub-ready, plan pipeline

Plan v6 is clean: 51 to import, 0 to add, 0 to change, 0 to destroy,
for Ashwathama op-srv-01. 62 VMs were fetched, 7 templates and 4
multi-disk VMs are excluded from the tfvars on purpose.

What changed in v7, nothing about the VMs, only about GitHub:

- The workflow moved from terraform/.github/workflows/ to
  .github/workflows/terraform-plan.yml at the repo root. GitHub
  only reads .github/workflows/ at the repo root, the old location
  never ran. terraform/.github/ is deleted.
- The workflow name and comments now say 51 VMs, not all 62 VMs.
  62 is how many were fetched, 51 is how many are in tfvars.
- Every Terraform step now runs with working-directory terraform,
  so fmt, init, validate and plan run where the .tf files live.
  From the repo root there are no .tf files, so the old workflow
  would have failed even if GitHub had found it.
- The workflow runs on the self-hosted runner, with Terraform
  1.16.1, env TF_VAR_proxmox_endpoint and TF_VAR_proxmox_api_token
  from GitHub Secrets PROXMOX_ENDPOINT and PROXMOX_API_TOKEN.
  Trigger: workflow_dispatch, and push to main for **.tf,
  **.tfvars and .github/workflows/terraform-plan.yml. No apply,
  no destroy, no import command.
- New root .gitignore: ignores .venv/, .terraform/, *.tfstate,
  *.tfstate.backup, out/, *.zip, __pycache__/, .env, and root
  *.auto.tfvars, except terraform/vms.auto.tfvars, which is
  committed on purpose, it has no secret in it, only VM config.
  The terraform/.gitignore is unchanged.
- New GITHUB.md at the root: what to push, what not to push,
  secrets setup, exact git commands to create repo ldc-terraform
  and push, and how to run the plan from the Actions tab.

How to run it: push to GitHub first, see GITHUB.md, set the two
secrets, then in GitHub open Actions, click "Terraform Plan,
Ashwathama 51 VMs", click Run workflow. Expected output: Plan:
51 to import, 0 to add, 0 to change, 0 to destroy.

## v6, 2026-12-03, final 1 to change, VM 149 initialization

Plan v5 was 51 to import, 0 to add, 1 to change, 0 to destroy.
The 1 VM is 149 d-as-ap-coe-hrbr-8-205, Harbor registry. Grep:
~ initialization {, + datastore_id = "local-lvm". Fix in v6:
the dynamic initialization block is removed from
terraform/modules/vm/main.tf, and the VM resource now has
lifecycle { ignore_changes = [initialization] }. Reason: VM 149
live has an initialization block with upgrade false and all
other fields null. Declaring the block in v5 made the provider
default datastore_id to "local-lvm", which is not live, so the
v5 plan wanted to add it. Upstream later removed
initialization.upgrade because it cannot be reliably set, so
ignoring the block is the right call, and a 0-change plan apply
will not touch it. initialization_upgrade is still captured by
fetch.py v3.3 into the CSV and the v1plus tfvars, for audit
only, and is documented as such in
terraform/modules/vm/variables.tf. It is passed through but
intentionally not used by the module. Do not re-add an
initialization block without re-checking the plan for VM 149
first. Description and hotplug for 149, cpu affinity for 131,
and cdrom "none" for 151 all matched in v5 and are unchanged
in v6, do not regress them. Re-fetch first, then copy
vms-v1plus.auto.tfvars into terraform/ and re-plan. Do not
apply until plan shows 0 to change. See the v6 commands at the
end of this file.

## v5, 2026-12-03, final 3 to change, affinity, description, initialization, cdrom none

Plan v4 was 51 to import, 0 to add, 3 to change, 0 to destroy.
The 3 VMs are 131, 149, 151. Fix in v5, fetch.py v3.3: cpu
affinity per VM from config "affinity", VM 131 live "0,1";
description per VM from config "description", VM 149 live
"Managed by Terraform."; hotplug per VM from config "hotplug",
VM 149 live "network,disk,usb"; initialization upgrade per VM
from config "ciupgrade", VM 149 live false. The module now
sets description, hotplug and cpu affinity per VM, and adds a
dynamic initialization block with upgrade only when
ciupgrade is set. Cdrom file_id "none" is now a real live
value, VM 151 live "none" on ide2, and the module includes a
cdrom block for it instead of omitting it. Re-fetch first,
then copy vms-v1plus.auto.tfvars into terraform/ and re-plan.
Do not apply until plan shows 0 to change. See
PER-VM-VALUES-NEEDED.md for the 3 VM IDs, the field mapping,
and the exact commands from the beginning.

## v4, 2026-12-03, 8 to change, on_boot and numa/hotplugged/queues

Plan v3 was 51 to import, 0 to add, 8 to change, 0 to destroy.
The 8 VMs are 111, 131, 135, 149, 150, 151, 154, 159.
Fix in v4, fetch.py v3.2: a missing onboot key in Proxmox config
means False, not null, because Proxmox treats missing onboot as
0 and the provider defaults on_boot to true. That fixes the 4x
on_boot diff. Also new per-VM fields: cpu numa from config
"numa", cpu hotplugged from config "vcpus", NIC queues from
net0 "queues". That fixes the 1 VM with numa true, hotplugged
2 and queues 4. The other 3 of the 8 VMs are unresolved from
the aggregate grep alone, see PER-VM-VALUES-NEEDED.md for the
per-VM diagnostic commands. Re-fetch first, then copy
vms-v1plus.auto.tfvars into terraform/ and re-plan. Do not
apply until plan shows 0 to change, or the remaining VMs are
identified from their full plan blocks.

## v3, 2026-12-03, per-VM values, 18 to change

Plan v2 was 51 to import, 0 to add, 18 to change, 0 to destroy.
The v2 module guessed host, firewall true, qcow2, virtio-scsi-single
and the ubuntu24 cdrom for every VM. That was wrong for 18 VMs.
In v3 there are no module defaults for those fields. Each VM
carries its own value from a fresh fetch.py v3.1 run, in
vms-v1plus.auto.tfvars. Re-fetch first, then copy that file into
terraform/ and re-plan. See PER-VM-VALUES-NEEDED.md for the 18
VM IDs, the field counts, and the exact commands. Do not apply
until plan shows 0 to change, except possibly the one VM with
numa, hotplugged and queues, which fetch.py does not capture yet.

# LDC clean rebuild, Ashwathama, 2026-12-03

Clean rebuild, from scratch. This folder replaces the old modular
pack, the VM 109 only pack, and the full 62 pack. Nothing here is
a patch on those packs. Read this file first, in order.

## v2 update, 2026-12-03, plan fixes

This folder is v2 of the clean rebuild. The live plan on
Vishal's laptop was 51 to import, 0 to add, 51 to change,
0 to destroy. All 51 VMs showed the same five differences.
The module in terraform/modules/vm/main.tf is fixed to the
live values, see PLAN-FIXES.md. The next plan should show
51 to import, 0 to add, 0 to change, 0 to destroy.
terraform/vms.auto.tfvars in this folder is now the 51 VM
list from that live plan, not 62. The 7 proven templates
(101, 103, 106, 108, 125, 127, 157) and the 4 multi-disk
VMs (100, 118, 146, 160) are out, see the header in that
file. Do not add them back without a per-VM check.

## What is in here

- fetch.py, version 3: read-only Proxmox fetcher. GET only, token
  from PVE_TOKEN_ASHWATHAMA env var only. Writes the config CSV,
  disks CSV, NICs CSV, a v2 schema tfvars, a v1 schema tfvars
  with --tfvars-v1, a reconciliation inventory CSV, and a run
  summary JSON. See the docstring in fetch.py for the full list.
- sheet.py: generates the sheet CSV, 28 columns in sheet order,
  from fetch.py output. Weekly, storage, costing and backup
  columns stay blank, see sheet.py, they are not guessed.
- tests/test_fetch.py and tests/test_sheet.py: offline tests,
  no network, no Proxmox. Result here, 2026-12-03:
  Ran 17 tests, OK. Command: python3 -W ignore -m unittest discover -s tests
- terraform/: clean Terraform pack, 51 VMs, plan only.
  main.tf, variables.tf, vms.auto.tfvars, modules/vm/, workflow,
  .gitignore, .terraform.lock.hcl. v2 module fixes in PLAN-FIXES.md.
- scripts/reconcile.py: offline comparison of two VM lists by ID.
- data/list-b-30-nov-pasted.tsv: the 30 Nov list as pasted, 49 rows.
- data/reconciliation.csv: output of reconcile.py on the two lists.
- RECONCILIATION.md: the 62 vs 53 answer, with exact counts.
- CHANGES.md: what changed from the old packs, and why.

## How the 62 vs 53 question is resolved

Read RECONCILIATION.md for the full answer. Short version:

- List A, 3 Dec: 62 VMs, IDs in terraform/vms.auto.tfvars.
- List B, 30 Nov pasted: 49 rows, serials 1, 28, 33 and 45 missing.
- Added vs pasted: 13 IDs. Removed vs pasted: 0. Common: 49.
- If the 4 missing rows are in List A, true added is 9, true
  removed is 0, true common is 53, and 62 - 53 = 9 matches.
  Serial 28 is almost certainly 141, serial 33 is 146, serial 45
  is 160, serial 1 is 100 or 101. Almost certainly is not proof.
- To close it, paste serials 1, 28, 33 and 45, with VM ID and name.
  Nothing else is missing for this question.
- From now on, fetch.py v3 writes out/ashwathama_vms_inventory.csv,
  one row per VM with ID, name, status and template flag, so a
  future comparison needs no paste.

## How to run fetch.py, on Vishal's laptop

fetch.py is named fetch.py on the laptop, usage is python3 fetch.py.
Do not run it here, this machine cannot reach Proxmox.

```
cd ~/Desktop/ldc
export PVE_TOKEN_ASHWATHAMA='vishal@pam!vishal_read_only=<fresh secret>'
python3 fetch.py --host ashwathama.opstree.net --node op-srv-01 --out out/ashwathama_vms_config.csv --tfvars vms.auto.tfvars --tfvars-v1 vms-v1.auto.tfvars --inventory-out out/ashwathama_vms_inventory.csv
```

That writes: config CSV, disks CSV, NICs CSV, v2 tfvars,
v1 tfvars, inventory CSV, and fetch_summary.json. If the run is
partial, outputs get a .PARTIAL suffix, previous good outputs
are preserved, and the exit code is 1. TLS verification is OFF
(verify=False), Proxmox uses a self-signed certificate, and
suppressing warnings is NOT certificate verification.

Check templates first, in the inventory file or the Proxmox UI,
before any import. Template candidates by name: 103, 106, 108,
101, 125, 127, 157. Template status is in the inventory file
after a v3 fetch.

## How to regenerate the sheet again

```
cd ~/Desktop/ldc
python3 sheet.py --in out/ashwathama_vms_config.csv --disks out/ashwathama_vms_disks.csv --out out/ashwathama_vms_sheet.csv
```

The sheet CSV has the 28 sheet columns in sheet order. Weekly
CPU and RAM, RAM Utilized GB, all Storage columns, VM Costing
and Backup Status stay blank. Fill weekly columns from the RRD
report, costing from the Cost Sheet, and Backup Status from the
VE backup jobs, or leave them blank. Do not hand edit the sheet
and then re-import it, regenerate it from fetch.py output.

## How to run the Terraform plan, 51 VMs

Download this whole folder to the laptop, for example as
~/Desktop/ldc/ldc-clean-2026-12-03-v2. Do not copy vms.auto.tfvars
over the one you already have without checking they match.
This folder's terraform/vms.auto.tfvars is the 51 VM list from
the live plan, templates and multi-disk VMs removed, see its header.

Step 1, rotate the token first. The old vishal_read_only token
was pasted in chat on 2026-11-30, and another token was pasted
in chat on 2026-12-03. In Proxmox UI, delete the exposed token,
create a fresh token for vishal@pam, Privilege Separation Yes,
role PVEAuditor. Save the secret only in your terminal, never
paste it in chat. Use single quotes around it in export, double
quotes break on the ! in the token, bash reports event not found.

Step 2, run the plan, on the laptop or the runner, where
Terraform 1.16.1 is installed and Proxmox is reachable.

```
cd ~/Desktop/ldc/ldc-clean-2026-12-03-v2/terraform
export TF_VAR_proxmox_endpoint='https://192.168.10.211:8006/api2/json'
export TF_VAR_proxmox_api_token='vishal@pam!vishal_read_only=<fresh secret>'
terraform init
terraform fmt -check -recursive
terraform validate
terraform plan -no-color
```

No -var-file flag, vms.auto.tfvars auto-loads. Expected, when
it works: 51 to import, 0 to add, 0 to change, 0 to destroy.
That is NOT verified yet, it needs this live plan. Paste the
full plan output back. Do not apply.

If plan still shows changes, do not apply. Note which VMs and
which fields differ, and search the plan log for "firewall",
"scsi_hardware", "cpu type", "iothread" and "cdrom", see
PLAN-FIXES.md. A VM that differs from the pattern in
PLAN-FIXES.md needs a per-VM override, not a module default.

The VM.Monitor 403 warnings in the last plan are warning only,
see PLAN-FIXES.md. The read-only PVEAuditor token cannot read
QEMU agent network interfaces, so the provider warns for each
VM and the plan still completes. Do not widen the token to fix
a warning.

## How to regenerate tfvars after import

Run fetch.py v3 again, as above. It writes a fresh v2 tfvars
and a fresh v1 tfvars. The v1 file goes into terraform/ as
vms.auto.tfvars, the v2 file is for the future v2 module
upgrade, do not mix them. Then run sheet.py again, as above,
and run terraform plan again. That is the whole loop: fetch,
sheet, plan. No hand editing of tfvars or sheet in between.

## What is still blocked

- The 4 missing 30 Nov rows, serials 1, 28, 33 and 45. Paste
  them to close the reconciliation. See RECONCILIATION.md.
- The live plan for all 62 VMs. It needs fresh credentials
  and a machine that can reach 192.168.10.211. This machine
  cannot reach it, and no live plan was run here.
- Token rotation, vishal_read_only and the GitHub runner token.
  Still owed, not done here.
- RAM mismatches on VM 139 and VM 168 between the two lists.
  Check them in Proxmox before import. See RECONCILIATION.md.
- S3 state before apply. State is local for the plan test
  only. Before any apply, add an S3 backend, one state file
  per site, with a DynamoDB lock table. Do not commit
  terraform.tfstate to Git. Apply only with reviewer approval.
  Destroy stays request-only with a backup check.
- op-pvx2 and whole-site completeness. Both exports are
  op-srv-01 only. op-pvx2 was down on 30 Nov, HTTP 596.

## Validation results, this machine, 2026-12-03

- Tests: python3 -W ignore -m unittest discover -s tests,
  Ran 17 tests, OK. 15 fetch tests, 2 sheet tests.
- Terraform, 1.16.1 at /tmp/terraform-bin/terraform:
  terraform fmt -check -recursive, exit 0.
  terraform init, succeeded, bpg/proxmox v0.125.0, matching ~> 0.81.
  terraform validate -no-color, Success, the configuration is valid, exit 0.
- terraform plan: NOT run. No fresh Proxmox credentials here,
  and 192.168.10.211 is not reachable from this machine.
  No VM or host change was made.
- No live Proxmox call was made anywhere in this rebuild.
  No push, no apply, no import command, no Notion update.
