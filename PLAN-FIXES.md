# PLAN-FIXES.md, v2 module fixes, 2026-12-03

Plan only, no apply, no import command, no push.

## Live plan result that caused these fixes

Run by Vishal on his laptop, 2026-12-03, from
ldc-clean-2026-12-03/terraform, with the fresh fetch.py v3
51 VM v1 tfvars:

Plan: 51 to import, 0 to add, 51 to change, 0 to destroy.

All 51 VMs showed the same systematic differences. The pasted
plan blocks for VMs 165, 166, 168, 169, 170 and 171 are the
evidence. The other 45 VMs were not pasted in full, so the
pattern for them is assumed from those six, not proven.
Confirm it before applying, see the check below.

The computed fields ipv4_addresses, ipv6_addresses and
network_interface_names showed [] -> (known after apply).
Those are computed values, not real changes. Do not chase them.

## Fix 1, network_device firewall

- Live: firewall true
- Module before: firewall not set, provider default false
- Plan: firewall true -> false
- Fix: network_device firewall = true in modules/vm/main.tf
- Source: plan blocks for VMs 165, 166, 168, 169, 170, 171,
  each shows firewall true -> false, MAC address present,
  model virtio, bridge vmbr0.

## Fix 2, scsi_hardware

- Live: scsi_hardware "virtio-scsi-single"
- Module before: not set, provider default "virtio-scsi-pci"
- Plan: scsi_hardware "virtio-scsi-single" -> "virtio-scsi-pci"
- Fix: scsi_hardware = "virtio-scsi-single" at resource level
  in modules/vm/main.tf
- Source: same six plan blocks, each shows the same change.

## Fix 3, cpu type

- Live: cpu type "host"
- Module before: cpu block had cores only, provider default "qemu64"
- Plan: cpu type "host" -> "qemu64"
- Fix: cpu type = "host" in the cpu block in modules/vm/main.tf
- Source: same six plan blocks, each shows type "host" -> "qemu64".
  Cores, sockets 1, and memory matched, no change there.

## Fix 4, disk iothread and file_format

- Live: disk iothread true, file_format "qcow2"
- Module before: disk block had datastore, interface scsi0 and
  size only, provider default iothread false
- Plan: disk iothread true -> false
- Fix: disk file_format = "qcow2", iothread = true in
  modules/vm/main.tf
- Source: same six plan blocks. Datastore local, interface scsi0,
  size, cache none, discard ignore, backup true, replicate true
  matched, no change there.

## Fix 5, cdrom

- Live: cdrom block, enabled false, file_id
  "local:iso/ubuntu-24.04-live-server-amd64.iso", interface "ide2"
- Module before: no cdrom block at all
- Plan: the whole cdrom block removed, enabled, file_id and
  interface all -> null
- Fix: cdrom block added in modules/vm/main.tf, with
  file_id = "local:iso/ubuntu-24.04-live-server-amd64.iso"
  and interface = "ide2".
- Note on enabled: cdrom "enabled" is NOT set in the fix.
  It is deprecated in bpg/proxmox 0.125 and no longer used.
  terraform validate warned about it when it was first added,
  and the provider docs say to set file_id to "none" to leave
  the drive empty. The live enabled=false is a legacy field
  the provider does not store. file_id is the value that
  decides what is in the drive. After removing enabled,
  validate is clean, Success, no warnings.
- Source: same six plan blocks, each shows the cdrom block
  removed. Boot order scsi0, ide2, net0 in those blocks is
  consistent with a cdrom on ide2.

## What was NOT changed

- tfvars schema: still v1, same fields as before.
- terraform/vms.auto.tfvars: now the 51 VM list from the live
  plan, not 62. The 7 proven templates (101, 103, 106, 108,
  125, 127, 157) and the 4 multi-disk VMs (100, 118, 146, 160)
  are out. Their entries are byte identical to the pasted
  62 VM file for the 51 kept, checked for VMs 102, 109 and 171.
  Do not add the 11 back without a per-VM check.
- required_providers fix in the child module, kept.
- BIOS seabios, machine null, agent enabled, operating_system
  l26, tags, name, node, vm_id: matched in the plan, no change.

## VM.Monitor 403 warnings, warning only

The live plan printed many warnings like this:

error waiting for VM network interfaces: error retrieving VM
network interfaces from agent: received an HTTP 403 response,
Reason: Permission check failed (/vms/112, VM.Monitor)

This is the read-only PVEAuditor token. It does not have
VM.Monitor, so the provider cannot read QEMU agent network
interfaces for any VM. The plan still completed, 51 to import.
This is a warning, not a failure, and not a plan change.
Do NOT widen the token to fix a warning. VM.Monitor is
all-or-nothing, it can run any command as root inside a VM
on Proxmox 8.1.3. The read-only token stays PVEAuditor.
If the agent interface list is needed later, that is a
separate decision, with Anurag and the CTO, not a side effect
of this import.

## Check before applying, Vishal must do this

The five fixes were observed on VMs 165, 166, 168, 169, 170
and 171, the only full plan blocks pasted in chat. Search
your full plan log, the output of the next plan run, for
these strings:

- "firewall"
- "scsi_hardware"
- "cpu type" and "type"
- "iothread"
- "cdrom"

Expected after the fix: no lines with ~ or - for those
fields, on any of the 51 VMs. If any VM still shows a change
for one of those fields, that VM differs from the pattern.
Do not apply for that VM. Note its VM ID and the differing
field, and tell Muse, that VM needs a per-VM override, not
a module default. The same applies to any other field that
shows a change in the next plan, for example a VM with a
different cpu type, a different scsi_hardware, or a different
cdrom file_id.

## Validation here, 2026-12-03

Terraform 1.16.1, installed in /tmp for validation only,
same version as on Vishal's laptop. No live plan run here,
no credentials here, 192.168.10.211 is not reachable from
this machine.

- terraform fmt -check -recursive: exit 0
- terraform init: succeeded, exit 0, bpg/proxmox v0.125.0,
  matching ~> 0.81
- terraform validate -no-color: Success, the configuration
  is valid, exit 0. First validate warned about cdrom
  "enabled" being deprecated, see Fix 5. After removing
  "enabled", validate is clean, no warnings.
- terraform plan: NOT run here. Expected live result:
  51 to import, 0 to add, 0 to change, 0 to destroy.
  That is NOT verified yet, it needs a live plan on
  Vishal's laptop or the runner, with a fresh token.

## Next commands for Vishal

Download this v2 folder to the laptop, for example as
~/Desktop/ldc/ldc-clean-2026-12-03-v2. Delete the old
terraform/vms.auto.tfvars with 62 entries first, do not
mix the two folders. Use single quotes around the token,
double quotes break on the !, bash reports event not found.

```
cd ~/Desktop/ldc/ldc-clean-2026-12-03-v2/terraform
export TF_VAR_proxmox_endpoint='https://192.168.10.211:8006/api2/json'
export TF_VAR_proxmox_api_token='vishal@pam!vishal_read_only=<fresh secret>'
terraform init
terraform fmt -check -recursive
terraform validate
terraform plan -no-color
```

No -var-file flag, vms.auto.tfvars auto-loads. Expected:
51 to import, 0 to add, 0 to change, 0 to destroy.
Paste the plan output back. Do not apply.
State is local for the plan test only. S3 state before
any apply remains in force.
