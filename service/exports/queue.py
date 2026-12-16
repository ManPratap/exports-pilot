import json
import os

import boto3


class Client:
    """Thin wrapper around SQS so the worker doesn't deal with queue URLs."""

    def __init__(self, sqs=None):
        self.sqs = sqs or boto3.client("sqs", region_name=os.environ.get("AWS_REGION", "eu-west-1"))
        self._urls = {}

    def _url(self, name):
        if name not in self._urls:
            self._urls[name] = self.sqs.get_queue_url(QueueName=name)["QueueUrl"]
        return self._urls[name]

    def receive(self, queue, wait_seconds=20):
        resp = self.sqs.receive_message(QueueUrl=self._url(queue), MaxNumberOfMessages=1, WaitTimeSeconds=wait_seconds)
        for msg in resp.get("Messages", []):
            job = json.loads(msg["Body"])
            job["receipt"] = (queue, msg["ReceiptHandle"])
            yield job

    def delete(self, receipt):
        queue, handle = receipt
        self.sqs.delete_message(QueueUrl=self._url(queue), ReceiptHandle=handle)


def client():
    return Client()
