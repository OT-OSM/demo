# v14, 2026-12-04. S3 backend, one state file per site.
# Bucket opstree-ldc-terraform-state, region ap-south-1,
# versioning on, encryption on, block public access.
# No DynamoDB lock table. Native S3 locking, use_lockfile
# is true, needs Terraform 1.9 or later, this pack uses
# 1.16.1. Create the bucket first, see S3-STATE.md.
# Never commit a tfstate file, .gitignore excludes it.
terraform {
  backend "s3" {
    bucket       = "opstree-ldc-terraform-state"
    key          = "ashwathama/terraform.tfstate"
    region       = "ap-south-1"
    encrypt      = true
    use_lockfile = true
  }
}
