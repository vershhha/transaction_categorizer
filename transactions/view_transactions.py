import os
from dotenv import load_dotenv
from database.db_oracle import execute_query
import pandas as pd

load_dotenv()

UNCATEGORIZED_CATEGORY_ID = os.getenv("UNCATEGORIZED_CATEGORY_ID")  # Use this constant throughout your project

def view_uncategorized_transactions(user_id):
    # Display transactions for user with category_id = 16 (uncategorized) with the given user_id 
    # Uses pandas DataFrame

    query = """
        SELECT transaction_id, description, amount, transaction_time
        FROM transactions
        WHERE category_id = :1 AND user_id = :2
        ORDER BY transaction_time DESC
    """
    results = execute_query(query, [UNCATEGORIZED_CATEGORY_ID, user_id])

    if not results:
        print("No uncategorized transactions found.")
        return []

    df = pd.DataFrame(results, columns=['Transaction ID', 'Description', 'Amount', 'Transaction Time'])
    print("\nUncategorized Transactions:")
    print(df.to_string(index=False))

    valid_transaction_ids = [row[0] for row in execute_query(
        """
        SELECT transaction_id FROM transactions WHERE user_id = :1 AND category_id = :2
        """, [user_id, UNCATEGORIZED_CATEGORY_ID]
    )]
    return valid_transaction_ids

def view_categories(user_id):
    categories = execute_query(
        """
        SELECT category_id, category_name 
        FROM category 
        WHERE created_by_userid = :1 OR created_by_userid IS NULL
        ORDER BY category_id
        """,
        [user_id]
    )

    if not categories:
        print("No categories found. Please create categories first.")
        return []

    df = pd.DataFrame(categories, columns=['Category ID', 'Category Name'])
    print("\nAvailable Categories:")
    print(df.to_string(index=False))

    valid_cat_ids = [row[0] for row in execute_query(
        "SELECT category_id FROM category WHERE created_by_userid = :1 OR created_by_userid IS NULL", [user_id]
    )]
    return valid_cat_ids

def fetch_all_transactions(user_id):
    query = """
        SELECT transaction_id, amount, description, category_id, transaction_time, payment_mode, payment_to, transaction_type
        FROM transactions
        WHERE user_id = :1
        ORDER BY transaction_time DESC
    """
    results = execute_query(query, [user_id])
    return results

