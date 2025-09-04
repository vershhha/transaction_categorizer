from contextlib import contextmanager
import oracledb
import os
import sys
from dotenv import load_dotenv

load_dotenv()  # loads environment variables from .env

@contextmanager
def get_connection():
    conn = None
    try:
        conn = oracledb.connect(
            user=os.getenv("ORACLE_USER"),
            password=os.getenv("ORACLE_PASSWORD"),
            dsn=os.getenv("ORACLE_DSN")
        )
        yield conn
    except oracledb.Error as e:
        print("Error connecting to Oracle DB:", e)
        sys.exit(1)
    finally:
        if conn:
            try:
                conn.close()
            except oracledb.Error:
                pass

def execute_query(query, params=None):
    #Executes a SELECT query and returns all results as a list of tuples.
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, params or {})
            return cursor.fetchall()

def execute_dml(query, params=None):
    #Executes an INSERT, UPDATE, or DELETE statement.
    with get_connection() as conn:
        with conn.cursor() as cursor:
            cursor.execute(query, params or {})
            conn.commit()
            return cursor.rowcount  # returns number of affected rows

def call_stored_procedure(proc_name, params=None):
    #Calls a stored procedure with optional parameters.
    with get_connection() as conn:
        with conn.cursor() as cursor:
            if params:
                cursor.callproc(proc_name, params)
            else:
                cursor.callproc(proc_name)
