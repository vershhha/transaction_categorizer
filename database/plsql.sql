-- 1. Update single transaction
CREATE OR REPLACE PROCEDURE update_transaction_category(
    p_user_id IN VARCHAR2,
    p_transaction_id IN VARCHAR2,
    p_new_category_id IN NUMBER
) AS
BEGIN
    UPDATE transactions
    SET category_id = p_new_category_id
    WHERE transaction_id = p_transaction_id
      AND user_id = p_user_id;
    COMMIT;
END;
/

-- 2. Update multiple transactions (bulk update)
CREATE OR REPLACE PROCEDURE update_transactions_category_bulk(
    p_user_id IN VARCHAR2,
    p_transaction_ids IN SYS.ODCIVARCHAR2LIST,  -- built-in array type
    p_new_category_id IN NUMBER
) AS
BEGIN
    FOR i IN 1 .. p_transaction_ids.COUNT LOOP
        UPDATE transactions
        SET category_id = p_new_category_id
        WHERE transaction_id = p_transaction_ids(i)
          AND user_id = p_user_id;
    END LOOP;
    COMMIT;
END;
/

-- 3. Validate transactions
CREATE OR REPLACE PROCEDURE validate_transactions(
    p_user_id IN VARCHAR2,
    p_transaction_ids IN SYS.ODCINUMBERLIST,
    p_valid_ids OUT SYS.ODCIVARCHAR2LIST
) AS
BEGIN
    p_valid_ids := SYS.ODCIVARCHAR2LIST();  -- initialize output
    FOR i IN 1 .. p_transaction_ids.COUNT LOOP
        DECLARE
            v_count NUMBER;
        BEGIN
            SELECT COUNT(*) INTO v_count
            FROM transactions
            WHERE transaction_id = p_transaction_ids(i)
              AND user_id = p_user_id;

            IF v_count > 0 THEN
                p_valid_ids.EXTEND;
                p_valid_ids(p_valid_ids.COUNT) := p_transaction_ids(i);
            END IF;
        END;
    END LOOP;
END;
/
