# ===============================
# Import Libraries
# ===============================
import boto3
import json
import hashlib
import os

# ===============================
# AWS Clients
# ===============================
# Credentials come from the environment or the AWS CLI profile (aws configure);
# they are never stored in the source code.
AWS_REGION = os.environ.get('AWS_REGION', 'eu-north-1')

sqs = boto3.client('sqs', region_name=AWS_REGION)

s3 = boto3.client('s3', region_name=AWS_REGION)

# ============================================
# Queue, S3 and dashboard settings (set as environment variables)
# ============================================
DASHBOARD_HOST = os.environ.get("DASHBOARD_HOST", "http://127.0.0.1:5000")

CRAWL_QUEUE_URL = os.environ['CRAWL_QUEUE_URL']
HEARTBEAT_QUEUE_URL = os.environ['HEARTBEAT_QUEUE_URL']
RESULT_QUEUE_URL = os.environ['RESULT_QUEUE_URL']

S3_BUCKET_NAME = os.environ['S3_BUCKET_NAME']

# ===============================
# SQS Helper Functions
# ===============================

# Function to send a message to SQS
def send_message_sqs(queue_url, message_type, payload, group_id="default"):
    message_body = {"type": message_type, "payload": payload}
    message = {"QueueUrl": queue_url, "MessageBody": json.dumps(message_body)}
    if queue_url.endswith(".fifo"):
        message["MessageGroupId"] = group_id
    response = sqs.send_message(**message)
    return response

# Function to receive messages from SQS
def receive_messages_sqs(queue_url, max_messages=10, wait_time=5):
    response = sqs.receive_message(QueueUrl=queue_url, MaxNumberOfMessages=max_messages, WaitTimeSeconds=wait_time)
    messages = response.get('Messages', [])
    parsed_messages = []
    for msg in messages:
        body = json.loads(msg['Body'])
        parsed_message = {"type": body.get("type"), "payload": body.get("payload"), "receipt_handle": msg['ReceiptHandle']}
        parsed_messages.append(parsed_message)
    return parsed_messages

# Function to delete a message from SQS
def delete_parsed_message_sqs(queue_url, parsed_message):
    receipt_handle = parsed_message.get("receipt_handle")
    if receipt_handle:
        return sqs.delete_message(QueueUrl=queue_url, ReceiptHandle=receipt_handle)

# ===============================
# S3 Helper Functions
# ===============================

# Function to upload content to S3
def upload_to_s3(content, key, metadata=None):
    response = s3.put_object(
        Bucket=S3_BUCKET_NAME,
        Key=key,
        Body=content.encode("utf-8") if isinstance(content, str) else content,
        Metadata=metadata or {}
    )
    return response

# Function to map a URL to an S3 key
def url_to_s3_key(url):
    hashed = hashlib.md5(url.encode()).hexdigest()
    return f"{hashed}.html"

# Function to download content from S3
def download_from_s3(key):
    obj = s3.get_object(Bucket=S3_BUCKET_NAME, Key=key)
    body = obj['Body'].read().decode('utf-8')
    url = obj['Metadata'].get("original_url", key)
    return url, body