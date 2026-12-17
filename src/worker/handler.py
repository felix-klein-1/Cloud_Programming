import io
import json
import os
import warnings

import boto3
from PIL import Image, ImageOps

S3 = boto3.client("s3")
TABLE = boto3.resource("dynamodb").Table(os.environ["TABLE"])
SIZES = {"preview": 320, "web": 1600}

Image.MAX_IMAGE_PIXELS = 25_000_000
warnings.simplefilter("error", Image.DecompressionBombWarning)


def handler(event, context):
    for message in event["Records"]:
        for record in json.loads(message["body"]).get("Records", []):
            process(record["s3"]["bucket"]["name"], record["s3"]["object"]["key"])


def process(bucket, job_id):
    job = TABLE.get_item(Key={"jobId": job_id}).get("Item")
    if not job or job["status"] == "DONE":
        return

    set_status(job_id, "PROCESSING")
    original = S3.get_object(Bucket=bucket, Key=job_id)["Body"].read()
    image = ImageOps.exif_transpose(Image.open(io.BytesIO(original))).convert("RGB")

    for name, size in SIZES.items():
        variant = image.copy()
        variant.thumbnail((size, size))
        buffer = io.BytesIO()
        variant.save(buffer, "JPEG", quality=80)
        S3.put_object(
            Bucket=os.environ["RESULTS_BUCKET"],
            Key=f"{job_id}/{name}.jpg",
            Body=buffer.getvalue(),
            ContentType="image/jpeg",
        )

    set_status(job_id, "DONE")


def set_status(job_id, status):
    TABLE.update_item(
        Key={"jobId": job_id},
        UpdateExpression="SET #s = :s",
        ExpressionAttributeNames={"#s": "status"},
        ExpressionAttributeValues={":s": status},
    )
