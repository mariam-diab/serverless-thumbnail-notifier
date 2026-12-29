# AWS Serverless Thumbnail & Notification

Uploading an image to S3 triggers a Lambda function that creates
a thumbnail and emails a pre-signed URL valid for 15 minutes.

**Services:** S3, Lambda, SNS, IAM, CloudWatch