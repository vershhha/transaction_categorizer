import os
import boto3
from dotenv import load_dotenv

load_dotenv()

def get_s3_client():
    # Returns a boto3 S3 client using environment profile or default credentials.
    profile = os.getenv("AWS_PROFILE", None)
    
    if profile:
        session = boto3.Session(profile_name=profile)
    else:
        session = boto3.Session()
    
    s3 = session.client('s3')
    return s3
