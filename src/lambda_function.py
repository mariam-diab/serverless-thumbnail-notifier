import io
import os
from urllib.parse import unquote_plus

import boto3
from botocore.config import Config
from PIL import Image, ImageOps

REGION = os.environ["AWS_REGION"]
THUMBNAIL_BUCKET = os.environ["THUMBNAIL_BUCKET"]
SNS_TOPIC_ARN = os.environ["SNS_TOPIC_ARN"]

MAX_SIZE = (200, 200)
URL_EXPIRY_SECONDS = 900  # 15 minutes

s3 = boto3.client(
    "s3",
    region_name=REGION,
    endpoint_url=f"https://s3.{REGION}.amazonaws.com",
    config=Config(signature_version="s3v4"),
)
sns = boto3.client("sns")


def lambda_handler(event, context):
    for record in event["Records"]:
        bucket = record["s3"]["bucket"]["name"]
        key = unquote_plus(record["s3"]["object"]["key"])
        print(f"Processing {bucket}/{key}")

        # 1. Download the original image
        original = s3.get_object(Bucket=bucket, Key=key)["Body"].read()

        # 2. Resize it, keeping the proportions
        image = ImageOps.exif_transpose(Image.open(io.BytesIO(original)))
        image = image.convert("RGB")
        image.thumbnail(MAX_SIZE)

        buffer = io.BytesIO()
        image.save(buffer, format="JPEG", quality=85)

        # 3. Save the thumbnail
        thumb_key = f"{os.path.splitext(key)[0]}-thumb.jpg"
        s3.put_object(
            Bucket=THUMBNAIL_BUCKET,
            Key=thumb_key,
            Body=buffer.getvalue(),
            ContentType="image/jpeg",
        )

        # 4. Create the pre-signed URL and publish it
        url = s3.generate_presigned_url(
            "get_object",
            Params={"Bucket": THUMBNAIL_BUCKET, "Key": thumb_key},
            ExpiresIn=URL_EXPIRY_SECONDS,
        )
        sns.publish(
            TopicArn=SNS_TOPIC_ARN,
            Subject="Your thumbnail is ready",
            Message=f"Thumbnail for {key} (link valid for 15 minutes):\n\n{url}",
        )
        print(f"Saved {thumb_key} and sent notification")

    return {"statusCode": 200}