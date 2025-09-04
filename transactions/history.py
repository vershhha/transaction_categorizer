from database.db_mongo import fetch_category_change_logs

def view_category_history(user_id):
    # Fetch and display category change history for a given user.
    # User can optionally filter by a specific transaction_id.
  
    print("\n--- View Category Change History ---")
    
    txn_choice = input("Do you want to filter by a specific transaction? (y/n): ").strip().lower()
    transaction_id = None

    if txn_choice == "y":
        transaction_id = input("Enter transaction_id: ").strip()

    limit_input = input("How many recent changes to display? (default 10): ").strip()
    limit = int(limit_input) if limit_input.isdigit() else 10

    logs = fetch_category_change_logs(user_id=user_id, transaction_id=transaction_id, limit=limit)
    
    if not logs:
        print("\nNo category change logs found.")
        return

    print(f"\nShowing last {len(logs)} category change(s):\n")
    for log in logs:
        print(f"Transaction ID: {log.get('transaction_id')}")
        print(f"Old Category: {log.get('old_category_id')}")
        print(f"New Category: {log.get('new_category_id')}")
        print(f"Changed At: {log.get('changed_at')}")
        print("-" * 40)
