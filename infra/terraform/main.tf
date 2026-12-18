
resource "aws_s3_bucket" "file_storage" {
  bucket = var.bucket_name

  tags = {
    Project     = "cloud-file-manager"
    Environment = "local"
    ManagedBy   = "terraform"
  }

  lifecycle {
    prevent_destroy = true
  }
}


resource "aws_s3_bucket_public_access_block" "file_storage" {
  bucket = aws_s3_bucket.file_storage.id

  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}


resource "aws_iam_role" "app_role" {
  name = var.app_role_name

  assume_role_policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"

        Principal = {
          Service = "ec2.amazonaws.com"
        }

        Action = "sts:AssumeRole"
      }
    ]
  })

  tags = {
    Project   = "cloud-file-manager"
    ManagedBy = "terraform"
  }
}

resource "aws_iam_policy" "app_s3_access" {
  name        = var.app_policy_name
  description = "Allow the application to manage objects in its S3 bucket"

  policy = jsonencode({
    Version = "2012-10-17"

    Statement = [
      {
        Effect = "Allow"

        Action = [
          "s3:PutObject",
          "s3:GetObject",
          "s3:DeleteObject"
        ]

        Resource = "${aws_s3_bucket.file_storage.arn}/*"
      },
      {
        Effect = "Allow"

        Action = [
          "s3:ListBucket"
        ]

        Resource = aws_s3_bucket.file_storage.arn
      }
    ]
  })

  tags = {
    Project   = "cloud-file-manager"
    ManagedBy = "terraform"
  }
}


resource "aws_iam_role_policy_attachment" "app_s3_access" {
  role       = aws_iam_role.app_role.name
  policy_arn = aws_iam_policy.app_s3_access.arn
}
