terraform {
    required_providers {
      aws = {
        source = "hashicorp/aws"
        version = "~> 5.0"
      }
    }
}

provider "aws" {
    region = "us-east-2"
}

resource "aws_s3_bucket" "bucket_relay" {
    bucket_prefix = "s3-relay-bucket-"
    force_destroy = true
}

resource "aws_iam_role" "lambda_role" {
    name = "s3_relay_lambda_role"

    assume_role_policy = jsonencode({
        Version = "2012-10-17"
        Statement = [{
            Action = "sts:AssumeRole"
            Effect = "Allow"
            Principal = {
                Service = "lambda.amazonaws.com"
            }
        }]
    })
}

data "archive_file" "lambda_zip" {
    type = "zip"
    source_dir = "${path.module}/../app/lambda"
    output_path = "${path.module}/lambda_function.zip"
}

resource "aws_lambda_function" "s3_relay_lambda" {
    filename = data.archive_file.lambda_zip.output_path
    function_name = "s3_relay_function"
    role = aws_iam_role.lambda_role.arn
    handler = "handler.lambda_handler"
    runtime = "python3.12"
    timeout = 10

    source_code_hash = data.archive_file.lambda_zip.output_base64sha256

    environment {
      variables = {
        SENDER_EMAIL = "seu_email_verificado@exemplo.com"
      }
    }
}

resource "aws_lambda_permission" "allow_s3" {
  statement_id = "AllowExecutionFromS3"
  action = "lambda:InvokeFunction"
  function_name = "aws_lambda_function.s3_relay_lambda.function_name"
  principal = "s3.amazonaws.com"
  source_arn = aws_s3_bucket.bucket_relay.arn
}

resource "aws_s3_bucket_notification" "bucket_notification" {
  bucket = aws_s3_bucket.bucket_relay.id
  
  lambda_function {
    lambda_function_arn = aws_lambda_function.s3_relay_lambda.arn
    events = ["s3:ObjectCreated:*"]
  }

  depends_on = [ aws_lambda_permission.allow_s3 ]
}