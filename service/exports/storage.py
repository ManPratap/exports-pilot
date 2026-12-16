import os

import boto3

BUCKET = os.environ.get("EXPORT_BUCKET", "exports-files")


def upload(export_id, html):
    s3 = boto3.client("s3", region_name=os.environ.get("AWS_REGION", "eu-west-1"))
    key = f"exports/{export_id}.html"
    s3.put_object(Bucket=BUCKET, Key=key, Body=html.encode("utf-8"), ContentType="text/html")
    return key
