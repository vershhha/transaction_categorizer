import os
from datetime import datetime
from .s3_client import get_s3_client
from dotenv import load_dotenv
from .glue_pyspark import trigger_glue_job

load_dotenv()
BUCKET_NAME = os.getenv("AWS_S3_BUCKET")

def upload_file(file_path, user_id, folder, trigger_job = True, delete_raw = False):
    """
    Uploads a local file to S3 under folder/user_id/.
    Example: raw/user123/transactions_user123.csv
    """
    s3 = get_s3_client()
    
    file_name = os.path.basename(file_path)       
    name, ext = os.path.splitext(file_name)
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

    s3_key = f"raw/{folder}/{user_id}/{name}-{timestamp}{ext}"
    
    s3.upload_file(file_path, BUCKET_NAME, s3_key)

    s3_uri = f"s3://{BUCKET_NAME}/{s3_key}"

    print(f"Uploaded {file_path} ->", s3_uri)

    if trigger_job:
        cleaned_s3_uri = trigger_glue_job(s3_key, user_id, folder, delete_raw=delete_raw)
        return cleaned_s3_uri

    return s3_uri
