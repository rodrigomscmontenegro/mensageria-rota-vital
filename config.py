import os
import boto3
from dotenv import load_dotenv

load_dotenv()

REQUIRED_VARIABLES = (
    "SQS_ENDPOINT_URL",
    "AWS_DEFAULT_REGION",
    "AWS_ACCESS_KEY_ID",
    "AWS_SECRET_ACCESS_KEY",
    "SQS_QUEUE_NAME"
)

for variable in REQUIRED_VARIABLES:
    if not os.getenv(variable):
        raise ValueError(
            f"Variável de ambiente obrigatória ausente: {variable}"
        )

sqs = boto3.client(
    "sqs",
    endpoint_url=os.environ["SQS_ENDPOINT_URL"],
    region_name=os.environ["AWS_DEFAULT_REGION"],
    aws_access_key_id=os.environ["AWS_ACCESS_KEY_ID"],
    aws_secret_access_key=os.environ["AWS_SECRET_ACCESS_KEY"]
)

url = sqs.get_queue_url(
    QueueName=os.environ["SQS_QUEUE_NAME"]
)["QueueUrl"]