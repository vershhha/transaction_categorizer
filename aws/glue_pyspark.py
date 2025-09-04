import os
from .s3_client import get_s3_client
import boto3
import time
from dotenv import load_dotenv

load_dotenv()
BUCKET_NAME = os.getenv("AWS_S3_BUCKET")
REGION = os.getenv("AWS_REGION")
GLUE_JOB_NAME = os.getenv("GLUE_JOB_NAME")


def trigger_glue_job(input_s3_uri, user_id, folder, delete_raw=False):
    # Trigger Glue ETL job for the uploaded CSV.
    glue_client = boto3.client("glue", region_name=REGION)
    s3_client = get_s3_client()

    
    file_name = os.path.basename(input_s3_uri)
    output_key = f"cleaned/{folder}/{user_id}/{file_name}"
    input_key = input_s3_uri

    args = {
        "--bucket_name": BUCKET_NAME,
        "--input_key": input_key,
        "--output_key": output_key,
    }

    response = glue_client.start_job_run(JobName=GLUE_JOB_NAME, Arguments=args)
    job_run_id = response["JobRunId"]
    print(f"Glue job started: {GLUE_JOB_NAME} (Run ID: {job_run_id})")

    # Poll for job completion
    while True:
        status_response = glue_client.get_job_run(JobName=GLUE_JOB_NAME, RunId=job_run_id)
        state = status_response["JobRun"]["JobRunState"]
        if state in ["SUCCEEDED", "FAILED", "STOPPED"]:
            print(f"Glue job finished with state: {state}")
            break
        time.sleep(5)

    if state != "SUCCEEDED":
        raise Exception(f"Glue job did not succeed. Final state: {state}")
    

    # Optionally delete raw file
    if delete_raw:
        s3_client = get_s3_client()
        s3_client.delete_object(Bucket=BUCKET_NAME, Key=input_key)
        print(f"Deleted raw file: s3://{BUCKET_NAME}/{input_key}")

    return f"s3://{BUCKET_NAME}/{output_key}"