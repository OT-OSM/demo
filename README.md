# LDC Terraform: Ashwathama

Manage the Ashwathama Proxmox VMs with Terraform. Ashwathama only, for now.
Hercules and Hanuman are not in this repo yet. They will be added the same
way, after their VMs are fetched.

## The idea, in simple words

Terraform is a tool that keeps a list of your VMs in code. It does not
create the VMs, they already exist in Proxmox. It reads Proxmox, compares
it with the list, and tells you what is different.

- `terraform plan`: shows what would change. It changes nothing.
- `terraform apply`: makes the change. Only run it after a plan is reviewed.
- State file: Terraform's record of what it manages. It lives in S3,
  not on your laptop. See S3-STATE.md.
- Import: adding an existing VM to Terraform's record, without
  creating or deleting it. The import blocks in main.tf do this.

## What is in this repo

```
.
fetch.py                    Read live VM config from Proxmox, write vms.auto.tfvars
sheet.py                    Build the sheet CSV from fetch.py output
README.md                   This file
S3-STATE.md                 S3 bucket and state file details
.github/workflows/ci.yml    GitHub plan workflow, Ashwathama only, no apply
terraform/
  modules/vm/               The one VM definition, used by every VM and template
    main.tf                 How a VM is described to Terraform
    variables.tf            Inputs the module takes
    outputs.tf              VM id and name, for reference
  ashwathama/               Ashwathama site only
    main.tf                 Provider, import blocks, VM and template loops
    variables.tf            Inputs: Proxmox endpoint, token, VMs, templates
    backend.tf              State in S3, key ashwathama/terraform.tfstate
    vms.auto.tfvars         The VM list, 55 VMs + 4 templates, made by fetch.py
    .terraform.lock.hcl     Locked provider version, do not edit by hand
```

## How to run it

On your laptop, in this repo folder. Token in an env var only, never in a file.

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install requests
export PVE_TOKEN_ASHWATHAMA='vishal@pam!vishal_read_only=<secret>'
export TF_VAR_proxmox_endpoint='https://192.168.10.211:8006/api2/json'
export TF_VAR_proxmox_api_token='vishal@pam!vishal_read_only=<secret>'
python3 fetch.py --site ashwathama --tfvars-v1plus vms-v1plus.auto.tfvars
cp vms-v1plus.auto.tfvars terraform/ashwathama/vms.auto.tfvars
cd terraform/ashwathama
terraform fmt
terraform init
terraform validate
terraform plan
```

`terraform init` reads the state from S3. If you have an old local state
file, run `terraform init -migrate-state` once, it moves it to S3.

## Secrets

- Proxmox token and endpoint: per site, in the GitHub Environment
  Ashwathama, as PROXMOX_API_TOKEN and PROXMOX_ENDPOINT. Each site
  gets its own token later, never reuse one site's token on another.
- AWS keys for S3 state: once, in Repository secrets, as
  AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY. Same keys for all
  sites, because it is the same bucket. The IAM user can only
  read and write that one bucket, nothing else.
- No secrets in this repo. The tfvars file has VM config only.

## GitHub workflow

`.github/workflows/ci.yml` runs `terraform plan` on the self-hosted
runner inside the LDC, on push to main and on manual run. It shows the
plan summary, e.g. `Plan: 58 to import, 0 to add, 0 to change`. There
is no apply step. Apply runs by hand, after a plan is reviewed.

## What is still open

- 58 vs 59: the tfvars file has 59 entries, 55 VMs + 4 templates,
  but the latest plan showed 58 to import, 0 to change. One resource
  is missing from the import list. Check the plan log before apply
  and find which ID it is. Do not guess.
- Templates 103, 106, 108: they were in the live list on 2026-12-03,
  but not in the live list on 2026-12-04. Only 101, 125, 127 and 157
  are in tfvars now. Check in Proxmox if 103, 106 and 108 still exist.
- RAM: VMs 139 and 168 were restarted on 2026-12-04. Live RAM now
  matches tfvars, 139 is 2048 MB, 168 is 4096 MB. The RAM override
  in fetch.py was removed in this version. Do not re-add it.
- VM 100: memory block is omitted on purpose, live RAM is 512 MB.
  See MEMORY_IGNORE_VM_IDS in fetch.py before changing its RAM.
- Hercules and Hanuman: not fetched yet. When ready, run
  `python3 fetch.py --site hercules --node <node name>` and the
  same for hanuman, then add terraform/hercules and
  terraform/hanuman folders, copied from ashwathama.
