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