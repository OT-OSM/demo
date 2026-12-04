# S3 state

State is the file Terraform uses to remember what it manages. It lives
in S3, not on a laptop, so it is not lost when a folder is deleted.

## Bucket

- Bucket: opstree-ldc-terraform-state
- Region: ap-south-1
- Versioning: on, so a bad state write can be rolled back
- Encryption: on, AES256
- Public access: blocked, all four settings
- No DynamoDB table. Locking is native S3, `use_lockfile = true`.
  That needs Terraform 1.9 or later, this repo uses 1.16.1.

Create it once, with the AWS CLI:

```bash
aws s3api create-bucket --bucket opstree-ldc-terraform-state --region ap-south-1 --create-bucket-configuration LocationConstraint=ap-south-1
aws s3api put-bucket-versioning --bucket opstree-ldc-terraform-state --versioning-configuration Status=Enabled
aws s3api put-bucket-encryption --bucket opstree-ldc-terraform-state --server-side-encryption-configuration '{"Rules":[{"ApplyServerSideEncryptionByDefault":{"SSEAlgorithm":"AES256"}}]}'
aws s3api put-public-access-block --bucket opstree-ldc-terraform-state --public-access-block-configuration BlockPublicAcls=true,IgnorePublicAcls=true,BlockPublicPolicy=true,RestrictPublicBuckets=true
```

## State files

One bucket, one file per site. The folder is made by Terraform itself,
do not create folders by hand.

- Ashwathama: ashwathama/terraform.tfstate
- Hercules: hercules/terraform.tfstate, when that site is added
- Hanuman: hanuman/terraform.tfstate, when that site is added

Backend, in terraform/ashwathama/backend.tf. Only the key changes
per site.

```hcl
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

## IAM user

User opstree-ldc-terraform can only list, read, write and delete
objects in this one bucket. It has no other AWS access. Its keys are
in Repository secrets, AWS_ACCESS_KEY_ID and AWS_SECRET_ACCESS_KEY.

## Rules

- Never commit a tfstate file. .gitignore excludes it.
- Never edit state by hand. Fix drift in tfvars, then plan.
- Plan only in GitHub. Apply by hand, after a plan is reviewed.
- Never run two applies at once. The S3 lockfile stops the second one.
