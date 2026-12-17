resource "aws_s3_bucket" "web" {
  bucket_prefix = "${var.project}-web-"
  force_destroy = true
}

resource "aws_s3_bucket" "originals" {
  bucket_prefix = "${var.project}-originale-"
  force_destroy = true
}

resource "aws_s3_bucket" "results" {
  bucket_prefix = "${var.project}-ergebnisse-"
  force_destroy = true
}

locals {
  buckets = {
    web       = aws_s3_bucket.web.id
    originals = aws_s3_bucket.originals.id
    results   = aws_s3_bucket.results.id
  }
}

resource "aws_s3_bucket_public_access_block" "all" {
  for_each                = local.buckets
  bucket                  = each.value
  block_public_acls       = true
  block_public_policy     = true
  ignore_public_acls      = true
  restrict_public_buckets = true
}

resource "aws_s3_bucket_server_side_encryption_configuration" "all" {
  for_each = local.buckets
  bucket   = each.value

  rule {
    apply_server_side_encryption_by_default {
      sse_algorithm = "AES256"
    }
  }
}

resource "aws_s3_bucket_lifecycle_configuration" "images" {
  for_each = {
    originals = aws_s3_bucket.originals.id
    results   = aws_s3_bucket.results.id
  }
  bucket = each.value

  rule {
    id     = "loeschen-nach-7-tagen"
    status = "Enabled"

    filter {}

    expiration {
      days = 7
    }
  }
}

resource "aws_s3_bucket_cors_configuration" "originals" {
  bucket = aws_s3_bucket.originals.id

  cors_rule {
    allowed_methods = ["POST"]
    allowed_origins = ["https://${aws_cloudfront_distribution.web.domain_name}"]
    allowed_headers = ["*"]
  }
}

resource "aws_s3_bucket_notification" "originals" {
  bucket = aws_s3_bucket.originals.id

  queue {
    queue_arn = aws_sqs_queue.jobs.arn
    events    = ["s3:ObjectCreated:*"]
  }

  depends_on = [aws_sqs_queue_policy.jobs]
}
