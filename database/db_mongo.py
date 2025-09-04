import os
from pymongo import MongoClient
from dotenv import load_dotenv
from contextlib import contextmanager
from datetime import datetime, timezone

load_dotenv()

MONGO_URI = os.getenv("MONGO_URI")
MONGO_DB_NAME = str(os.getenv("MONGO_DB_NAME"))

@contextmanager
def get_mongo_db():
    client = None
    try:
        client = MongoClient(MONGO_URI)
        db = client[MONGO_DB_NAME]
        yield db
    finally:
        if client:
            client.close()

def create_category_log(user_id, transaction_id, old_category_id, new_category_id):
    log_doc = {
        "user_id": user_id,
        "transaction_id": transaction_id,
        "old_category_id": old_category_id,
        "new_category_id": new_category_id,
        "changed_at": datetime.now(timezone.utc)
    }
    return log_doc

def log_category_changes(logs):
    #bulk updation of logs
    try:
        with get_mongo_db() as db:
            logs_collection = db.category_logs
            logs_collection.insert_many(logs)
    except Exception as e:
        print(f"Error logging category changes: {e}")

def fetch_category_change_logs(user_id=None, transaction_id=None, limit=10):
    # Fetch category change logs filtered by optional user_id or transaction_id, 
    # sorted by most recent first, limited to `limit` results.
    try:
        with get_mongo_db() as db:
            logs_collection = db.category_logs

            query = {}

            if user_id:
                query['user_id'] = user_id
            
            if transaction_id:
                query['transaction_id'] = transaction_id

            cursor = logs_collection.find(query).sort('changed_at', -1).limit(limit)
            return list(cursor)
    except Exception as e:
        print(f"Error fetching logs: {e}")
        return []  # return empty list if fetching fails
    
def fetch_category_change_all_logs(user_id):
    try:
        with get_mongo_db() as db:
            logs_collection = db.category_logs
            query = {}
            cursor = logs_collection.find(query).sort('changed_at', -1)
            return list(cursor)
    except Exception as e:
        print(f"Error fetching logs: {e}")
        return []


