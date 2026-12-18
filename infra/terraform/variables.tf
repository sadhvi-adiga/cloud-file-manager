
variable "bucket_name" {
  description = "S3 bucket used by the Cloud File Manager application"
  type        = string
  default     = "cloud-file-manager-files"
}

variable "app_role_name" {
  description = "IAM role name for the Cloud File Manager application"
  type        = string
  default     = "cloud-file-manager-app-role"
}

variable "app_policy_name" {
  description = "IAM policy name for application S3 access"
  type        = string
  default     = "cloud-file-manager-s3-policy"
}
