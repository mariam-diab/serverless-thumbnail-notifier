data "archive_file" "pillow" {
  type        = "zip"
  source_dir  = "${path.module}/build/layer"
  output_path = "${path.module}/build/pillow-layer.zip"
}

resource "aws_lambda_layer_version" "pillow" {
  layer_name               = "pillow-python312-tf"
  filename                 = data.archive_file.pillow.output_path
  source_code_hash         = data.archive_file.pillow.output_base64sha256
  compatible_runtimes      = ["python3.12"]
  compatible_architectures = ["x86_64"]
}

data "archive_file" "lambda" {
  type        = "zip"
  source_file = "${path.module}/src/lambda_function.py"
  output_path = "${path.module}/build/lambda.zip"
}

resource "aws_lambda_function" "thumbnail" {
  function_name = "generate-thumbnail-tf"
  role          = aws_iam_role.lambda.arn

  filename         = data.archive_file.lambda.output_path
  source_code_hash = data.archive_file.lambda.output_base64sha256
  handler          = "lambda_function.lambda_handler"

  runtime       = "python3.12"
  architectures = ["x86_64"]
  layers        = [aws_lambda_layer_version.pillow.arn]

  memory_size = 512
  timeout     = 30

  environment {
    variables = {
      THUMBNAIL_BUCKET = aws_s3_bucket.thumbnails.bucket
      SNS_TOPIC_ARN    = aws_sns_topic.notifications.arn
    }
  }

  lifecycle {
    ignore_changes = [
      filename,
      source_code_hash,
    ]
  }
}