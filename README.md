# AWS Serverless Thumbnail & Notification

Uploading an image to S3 triggers a Lambda function that creates a
thumbnail and emails a pre-signed URL valid for 15 minutes.

![Architecture](docs/architecture.jpeg)

## How it works

1. An image is uploaded to the source S3 bucket.
2. S3 triggers the Lambda function.
3. Lambda resizes the image and saves it to the thumbnails bucket.
4. Lambda publishes a pre-signed URL to SNS.
5. SNS emails the link to the subscriber.

## Deploy

Requires Terraform, Python with pip, and configured AWS credentials.
S3 bucket names are globally unique, so change them in `s3.tf` first.

```bash
python -m pip install Pillow --platform manylinux2014_x86_64 --implementation cp --python-version 3.12 --only-binary=:all: --target build/layer/python
cp example.tfvars terraform.tfvars   # then add your email
terraform init
terraform apply
```

Then confirm the subscription from the email AWS sends you.