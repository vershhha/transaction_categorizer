from database.stored_procedures import (
    update_single_category,
    update_bulk_category,
    validate_transactions
)
from database.db_mongo import create_category_log, log_category_changes
from database.db_oracle import execute_query
from transactions.view_transactions import (
    view_uncategorized_transactions,
    view_categories
)

def assign_category(user_id):
    # Step 1: Show uncategorized transactions
    txn_list = view_uncategorized_transactions(user_id)  # prints and returns txn_ids
    if not txn_list:
        return

    # Step 2: Show categories
    cat_list = view_categories(user_id)  # prints and returns category_ids
    if not cat_list:
        return

    # Step 3: Take user input
    txn_input = input("Enter transaction IDs to categorize (comma-separated): ").split(",")
    txn_input = [t.strip() for t in txn_input]
    category_id = input("Enter category ID to assign: ").strip()

    # Step 4: Validate transactions
    valid_txns = validate_transactions(user_id, txn_input)
    invalid_txns = set(txn_input) - set(valid_txns)
    if invalid_txns:
        print("Invalid or unauthorized transaction IDs:", invalid_txns)
    if not valid_txns:
        print("No valid transactions to assign.")
        return

    # Step 5: Fetch old category for logging
    logs = []
    for txn_id in valid_txns:
        # Here you would fetch old category from DB. Placeholder: None
        result = execute_query("SELECT category_id FROM transactions WHERE transaction_id = :1", [txn_id])
        old_category_id = result[0][0] if result else None
        log = create_category_log(user_id, txn_id, old_category_id, category_id)
        logs.append(log)

    # Step 6: Call stored procedure
    if len(valid_txns) == 1:
        update_single_category(user_id, valid_txns[0], category_id)
    else:
        update_bulk_category(user_id, valid_txns, category_id)

    # Step 7: Log changes in MongoDB
    log_category_changes(logs)

    print("Category assignment successful for:", valid_txns)
    print("Updated category is:", category_id)
