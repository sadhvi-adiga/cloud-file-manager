
output "s3_bucket_name" {
  description = "Application S3 bucket name"
  value       = aws_s3_bucket.file_storage.bucket
}

output "s3_bucket_arn" {
  description = "Application S3 bucket ARN"
  value       = aws_s3_bucket.file_storage.arn
}

output "iam_role_name" {
  description = "Application IAM role name"
  value       = aws_iam_role.app_role.name
}

output "iam_role_arn" {
  description = "Application IAM role ARN"
  value       = aws_iam_role.app_role.arn
}

output "iam_policy_arn" {
  description = "Application S3 policy ARN"
  value       = aws_iam_policy.app_s3_access.arn
}
