from .db_oracle import call_stored_procedure, get_connection

def update_single_category(user_id, transaction_id, new_category_id):
    call_stored_procedure("update_transaction_category", [user_id, transaction_id, new_category_id])

def update_bulk_category(user_id, transaction_ids, new_category_id):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            # Create Oracle array type (ODCINUMBERLIST)
            varchar_list_type = conn.gettype("SYS.ODCIVARCHAR2LIST")
            transaction_array = varchar_list_type.newobject()
            for t_id in transaction_ids:
                transaction_array.append(str(t_id))

            cursor.callproc("update_transactions_category_bulk", [user_id, transaction_array, new_category_id])

def validate_transactions(user_id, transaction_ids):
    with get_connection() as conn:
        with conn.cursor() as cursor:
            varchar_list_type = conn.gettype("SYS.ODCIVARCHAR2LIST")
            input_array = varchar_list_type.newobject()
            for t_id in transaction_ids:
                input_array.append(t_id)

            output_array = varchar_list_type.newobject()

            result = cursor.callproc("validate_transactions", [user_id, input_array, output_array])

            valid_ids = [x for x in result[2]]
            return valid_ids

