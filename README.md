# 🧾 Transaction Categorizer — Manual Categorization System

A **Python-driven full-stack data engineering and analytics project** built to manage and categorize financial transactions.  
This system combines **Oracle, MongoDB, AWS, Snowflake, PySpark, and Tableau** into one unified workflow — all controlled through a **menu-driven Python interface**.

The main focus is on **Manual Categorization**, enabling users to review and update transactions that remain uncategorized after automated processing.  



## Project Objective

The **Transaction Categorizer** helps users:
- View transactions labeled as “MISC” (uncategorized).
- Manually assign or update their categories.
- Log each change for audit history.
- Maintain backups and ETL pipelines using AWS and Snowflake.
- Analyze and visualize categorized spending using PySpark and Tableau.



## Core Technologies Implemented

| Category | Technologies Used |
|-----------|------------------|
| **Backend Databases** | Oracle (primary), MongoDB (logs) |
| **Data Processing** | Python, Pandas, NumPy, PySpark |
| **ETL & Cloud** | AWS S3, AWS Glue, Snowflake |
| **Visualization** | Matplotlib, Tableau |
| **Scripting / Logic** | PL/SQL (stored procedures & functions) |
| **Version Control** | GitLab |
| **Testing** | Manual test cases in Python |



## System Architecture

The system architecture comprises the following components: An Oracle database stores transaction and user data. A Python-based manual categorizer provides a front-end for categorizing transactions. MongoDB logs user actions, while AWS S3 serves as a backup for raw and cleaned data. AWS Glue performs ETL operations, feeding data into a Snowflake database for backup and analysis. Finally, PySpark and Tableau are used for visual insights.


## Project Structure

The project structure is organized as follows:

*   `/project_root`
    *   `main.py`: Menu-driven front-end application.
    *   `/auth`
        *   `auth.py`: Handles user authentication and verification.
    *   `/database`
        *   `db_oracle.py`: Manages connection to Oracle and executes queries.
        *   `db_mongo.py`: Manages connection to MongoDB and logs actions.
        *   `plsql.sql`: Contains stored procedures and functions for Oracle.
        *   `stored_procedures.py`: Executes PL/SQL procedures from Python.
    *   `/transactions`
        *   `view_transactions.py`: Displays uncategorized transactions using Pandas.
        *   `assign_category.py`: Implements manual categorization and logging.
        *   `history.py`: Displays change logs from MongoDB.
    *   `/analytics`
        *   `pyspark_analysis.py`: Performs category and time-based analytics using PySpark.
    *   `/aws`
        *   `aws_pipeline.py`: Integrates all AWS operations.
        *   `export_raw_data.py`: Exports data from Oracle and MongoDB.
        *   `s3_client.py`: Manages connection to AWS S3.
        *   `s3_upload.py`: Uploads data to S3.
        *   `glue_pyspark.py`: Triggers AWS Glue ETL jobs.
        *   `snowflake_loader.py`: Loads processed data into Snowflake.
        *   `tableau.py`: Refreshes Tableau dashboards.
    *  `.env.example`: lists required credentials.



## Database Schema

**category**
*   `category_id`: NUMBER, PRIMARY KEY
*   `category_name`: VARCHAR2(255), NOT NULL
*   `description`: VARCHAR2(500)
*   `keywords`: CLOB
*   `created_by_userid`: VARCHAR2(36)
*   `created_at`: TIMESTAMP, DEFAULT CURRENT_TIMESTAMP
*   `updated_at`: TIMESTAMP, DEFAULT CURRENT_TIMESTAMP

**users**
*   `user_id`: VARCHAR2(5), PRIMARY KEY
*   `email_id`: VARCHAR2(100), UNIQUE, NOT NULL
*   `password`: VARCHAR2(255), NOT NULL
*   `is_verified`: CHAR(1), DEFAULT 'N'
*   `is_loggedIn`: CHAR(1), DEFAULT 'N'
*   `last_modified`: TIMESTAMP, DEFAULT CURRENT_TIMESTAMP
*   `token`: VARCHAR2(255)

**transactions**
*   `transaction_id`: VARCHAR2(5), PRIMARY KEY
*   `user_id`: VARCHAR2(5), NOT NULL, FOREIGN KEY referencing `users(user_id)`
*   `amount`: FLOAT, NOT NULL
*   `description`: VARCHAR2(20)
*   `category_id`: NUMBER, FOREIGN KEY referencing `category(category_id)`
*   `transaction_time`: TIMESTAMP, DEFAULT CURRENT_TIMESTAMP
*   `payment_mode`: VARCHAR2(8)
*   `payment_to`: VARCHAR2(50)
*   `transaction_type`: VARCHAR2(20)
