resource "aws_s3_bucket" "source" {
  bucket = "source-images-2026-tf"
}
resource "aws_s3_bucket" "thumbnails" {
  bucket = "thumbnails-2026-tf"
}