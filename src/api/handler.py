import json
import os
import time
import uuid

import boto3
from botocore.config import Config

REGION = os.environ["AWS_REGION"]
TABLE = boto3.resource("dynamodb").Table(os.environ["TABLE"])
S3 = boto3.client(
    "s3",
    region_name=REGION,
    endpoint_url=f"https://s3.{REGION}.amazonaws.com",
    config=Config(signature_version="s3v4", s3={"addressing_style": "virtual"}),
)
ALLOWED_TYPES = {"image/jpeg", "image/png"}
MAX_SIZE = 10 * 1024 * 1024
LINK_SECONDS = 300
KEEP_SECONDS = 7 * 24 * 3600


def handler(event, context):
    user = event["requestContext"]["authorizer"]["jwt"]["claims"]["sub"]
    if event["routeKey"] == "POST /jobs":
        return create_job(user, json.loads(event.get("body") or "{}"))
    return get_job(user, event["pathParameters"]["id"])


def create_job(user, body):
    content_type = body.get("contentType")
    if content_type not in ALLOWED_TYPES:
        return response(400, {"message": "Nur JPEG oder PNG"})

    job_id = str(uuid.uuid4())
    now = int(time.time())
    TABLE.put_item(Item={
        "jobId": job_id,
        "owner": user,
        "status": "UPLOADING",
        "createdAt": now,
        "expiresAt": now + KEEP_SECONDS,
    })
    upload = S3.generate_presigned_post(
        os.environ["ORIGINALS_BUCKET"],
        job_id,
        Fields={"Content-Type": content_type},
        Conditions=[{"Content-Type": content_type}, ["content-length-range", 1, MAX_SIZE]],
        ExpiresIn=LINK_SECONDS,
    )
    return response(201, {"jobId": job_id, "upload": upload})


def get_job(user, job_id):
    item = TABLE.get_item(Key={"jobId": job_id}).get("Item")
    if not item or item["owner"] != user:
        return response(404, {"message": "Auftrag nicht gefunden"})

    result = {"jobId": job_id, "status": item["status"]}
    if item["status"] == "DONE":
        result["downloads"] = {
            name: S3.generate_presigned_url(
                "get_object",
                Params={
                    "Bucket": os.environ["RESULTS_BUCKET"],
                    "Key": f"{job_id}/{name}.jpg",
                    "ResponseContentDisposition": f'attachment; filename="{name}.jpg"',
                },
                ExpiresIn=LINK_SECONDS,
            )
            for name in ("preview", "web")
        }
    return response(200, result)


def response(status, body):
    return {
        "statusCode": status,
        "headers": {"Content-Type": "application/json"},
        "body": json.dumps(body),
    }
