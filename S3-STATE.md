# S3 state, v14, 2026-12-04

State is S3 now, his decision 2026-12-04. It replaces the v13
local state, where terraform.tfstate lived on the runner VM and
would be lost if that VM was rebuilt or its workspace cleaned.
One S3 bucket holds three separate state files, one per site.
The three sites are three separate Proxmox clusters, not
dev, staging and prod.

## Bucket

- Bucket name: opstree-ldc-terraform-state
- Region: ap-south-1
- Versioning: ON, so a bad state write can be rolled back to
  the previous version in the S3 console
- Encryption: ON, SSE-S3, the default AWS managed key is enough
  for this state, no KMS key is needed
- Block public access: ON, all four settings, the bucket is
  never public
- No DynamoDB lock table. Locking is native S3 locking,
  use_lockfile = true in every backend.tf. That needs
  Terraform 1.9 or later, this pack uses 1.16.1. Do NOT
  create a DynamoDB table, it is not used and not needed.

Create the bucket once, from a machine with AWS access to the
account that owns the LDC state. These commands use the AWS CLI:

```
aws s3api create-bucket --bucket opstree-ldc-terraform-state --region ap-south-1 --create-bucket-configuration LocationConstraint=ap-south-1
aws s3api put-bucket-versioning --bucket opstree-ldc-terraform-state --versioning-configuration Status=Enabled
aws s3api put-bucket-encryption --bucket opstree-ldc-terraform-state --server-side-encryption-configuration '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}'
aws s3api put-public-access-block --bucket opstree-ldc-terraform-state --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
```

Check it afterwards:

```
aws s3api get-bucket-versioning --bucket opstree-ldc-terraform-state
aws s3api get-bucket-encryption --bucket opstree-ldc-terraform-state
aws s3api get-public-access-block --bucket opstree-ldc-terraform-state
```

## State files, one per site

- Ashwathama: ashwathama/terraform.tfstate
- Hercules: hercules/terraform.tfstate
- Hanuman: hanuman/terraform.tfstate

## backend.tf, Ashwathama

This is the file at terraform/ashwathama/backend.tf:

```
terraform {
  backend "s3" {
    bucket       = "opstree-ldc-terraform-state"
    key          = "ashwathama/terraform.tfstate"
    region       = "ap-south-1"
    encrypt      = true
    use_lockfile = true
  }
}
```

## backend.tf, Hercules

This is the file at terraform/hercules/backend.tf. Only the
key changes:

```
terraform {
  backend "s3" {
    bucket       = "opstree-ldc-terraform-state"
    key          = "hercules/terraform.tfstate"
    region       = "ap-south-1"
    encrypt      = true
    use_lockfile = true
  }
}
```

## backend.tf, Hanuman

This is the file at terraform/hanuman/backend.tf. Only the
key changes:

```
terraform {
  backend "s3" {
    bucket       = "opstree-ldc-terraform-state"
    key          = "hanuman/terraform.tfstate"
    region       = "ap-south-1"
    encrypt      = true
    use_lockfile = true
  }
}
```

## Migrate from local state, Ashwathama only

Hercules and Hanuman have no local state, they have never
been planned, so there is nothing to migrate for them. Only
Ashwathama has a local terraform.tfstate, from the v12 and
v13 runs on the laptop. Migrate it once, per site folder,
after the bucket exists:

```
cd terraform/ashwathama
terraform init -migrate-state
```

Terraform asks to confirm copying the local state to S3.
Answer yes. It writes the state to
ashwathama/terraform.tfstate in the bucket and leaves the
local file in place as a backup, it does not delete it.
Keep that local copy somewhere safe until the first S3
plan is clean, then it can be removed. Do NOT commit it.

If there is no local state file, because the laptop folder
was deleted between versions, skip the migrate step and
run plain init instead:

```
cd terraform/ashwathama
terraform init
```

Then plan as normal, see IMPORT-62.md. The plan imports
the VMs into the fresh S3 state, nothing is created or
destroyed by the import itself.

## Init without the bucket, local check only

The bucket may not exist yet when this pack is checked.
For a local fmt and validate check only, init with the
backend disabled, so Terraform does not try to reach S3:

```
cd terraform/ashwathama
terraform init -backend=false
terraform validate
```

That installs the provider and validates the config, it
does not read or write state, and it does not plan. A real
plan needs the bucket and plain `terraform init`.

## Rules

- Never commit a tfstate file. .gitignore excludes *.tfstate
  and *.tfstate.backup. A committed state file stays in Git
  history even after you delete the file.
- Never hand edit state in the S3 console. Fix drift with
  tfvars and plan, never by editing state.
- Never run two applies at once. The S3 lockfile stops the
  second one, that is the point of use_lockfile = true.
- Apply only with reviewer approval, plan only in GitHub.
  Destroy stays a separate request-only workflow with a
  backup check.
