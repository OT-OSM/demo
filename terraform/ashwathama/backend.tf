# State lives in S3, one bucket, one file per site. No DynamoDB.
# Locking is native S3, use_lockfile needs Terraform 1.9 or later.
terraform {
  backend "s3" {
    bucket       = "opstree-ldc-terraform-state"
    key          = "ashwathama/terraform.tfstate"
    region       = "ap-south-1"
    encrypt      = true
    use_lockfile = true
  }
}
