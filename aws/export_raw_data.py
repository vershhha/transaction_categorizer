from database.db_mongo import fetch_category_change_all_logs
from transactions.view_transactions import fetch_all_transactions
from .s3_upload import upload_file
import os
from bson import json_util
import csv


EXPORT_DIR = "aws/data"
os.makedirs(EXPORT_DIR, exist_ok=True)


def export_transactions(user_id, glue_trigger):
    #Fetches all transactions for a user, saves them as CSV and uploads to S3.
    transactions = fetch_all_transactions(user_id)
    if not transactions:
        print(f"No transactions found for user {user_id}")
        return None
    
    fieldnames = ['transaction_id', 'amount', 'description', 'category_id', 'transaction_time', 'payment_mode', 'payment_to', 'transaction_type']

    # Convert list of tuples -> list of dicts
    transactions_dicts = [dict(zip(fieldnames, row)) for row in transactions]

    file_path = os.path.join(EXPORT_DIR, f"transactions.csv")

    # Save to CSV
    with open(file_path, "w", newline="") as csvfile:
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(transactions_dicts)

    # Upload to S3

    s3_url = upload_file(file_path, user_id, trigger_job=glue_trigger, folder="transactions")
    return s3_url


def export_logs(user_id, glue_trigger):
    # Fetches category change logs for a user, saves them as JSON, and uploads to S3.

    logs = fetch_category_change_all_logs(user_id)
    if not logs:
        print(f"No logs found for user {user_id}")
        return None

    file_path = os.path.join(EXPORT_DIR, f"logs.json")

    # Save to JSON
    with open(file_path, "w") as jsonfile:
        jsonfile.write(json_util.dumps(logs, indent=2))

    # Upload to S3
    s3_url = upload_file(file_path, user_id, trigger_job=glue_trigger, folder="logs")
    return s3_url

