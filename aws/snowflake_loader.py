import snowflake.connector
import os
from dotenv import load_dotenv

load_dotenv()

def load_to_snowflake(cleaned_s3_path, user_id):
    stage = os.getenv("SNOWFLAKE_STAGE")  # e.g., "my_s3_stage"
    bucket = os.getenv("AWS_S3_BUCKET")

    # Validate S3 path and convert to stage path
    if not cleaned_s3_path.startswith(f"s3://{bucket}/"):
        raise ValueError("Invalid S3 path")
    
    relative_path = cleaned_s3_path.split(f"s3://{bucket}/")[1]
    stage_path = f"@{stage}/{relative_path}"

    print(stage_path)

    # Connect to Snowflake
    conn = snowflake.connector.connect(
        user=os.getenv("SNOWFLAKE_USER"),
        password=os.getenv("SNOWFLAKE_PASSWORD"),
        account=os.getenv("SNOWFLAKE_ACCOUNT"),
        warehouse=os.getenv("SNOWFLAKE_WAREHOUSE"),
        database=os.getenv("SNOWFLAKE_DATABASE"),
        schema=os.getenv("SNOWFLAKE_SCHEMA"),
    )
    cur = conn.cursor()

    print(f'Uploading transactions data to Snowflake from file: {stage_path}...')

    
    # Create a temporary table for staging
    cur.execute("""
        CREATE TEMP TABLE temp_transactions (
            transaction_id STRING,
            amount FLOAT,
            description STRING,
            category_id STRING,
            transaction_time TIMESTAMP,
            payment_mode STRING,
            payment_to STRING,
            transaction_type STRING
        );
    """)
    
    # Load the CSV into temp table
    cur.execute(f"""
        COPY INTO temp_transactions
        FROM '{stage_path}'
        FILE_FORMAT = (TYPE = CSV FIELD_OPTIONALLY_ENCLOSED_BY='"' SKIP_HEADER=1);
    """)

    # Insert only new rows into main table, injecting user_id
    cur.execute(f"""
        INSERT INTO transactions (
            user_id, transaction_id, amount, description, category_id,
            transaction_time, payment_mode, payment_to, transaction_type
        )
        SELECT
            '{user_id}' AS user_id,
            t.$1::STRING AS transaction_id,
            t.$2::FLOAT AS amount,
            t.$3::STRING AS description,
            t.$4::STRING AS category_id,
            t.$5::TIMESTAMP AS transaction_time,
            t.$6::STRING AS payment_mode,
            t.$7::STRING AS payment_to,
            t.$8::STRING AS transaction_type
        FROM temp_transactions t
        WHERE NOT EXISTS (
            SELECT 1 FROM transactions tr
            WHERE tr.transaction_id = t.$1
            AND tr.user_id = '{user_id}'
        );
    """)


    conn.commit()
    cur.close()
    conn.close()

    print("✅ Data loaded into Snowflake successfully")