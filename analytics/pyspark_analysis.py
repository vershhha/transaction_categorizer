from pyspark.sql import SparkSession
from pyspark.sql.types import StructType, StructField, StringType, FloatType, TimestampType
from pyspark.sql.functions import month, weekofyear, dayofweek, col, concat, lit, udf
import matplotlib.pyplot as plt
from database.db_oracle import execute_query
import calendar

def fetch_transactions(user_id):
    # Fetch user transactions with category names from Oracle DB.
    query = """
        SELECT t.transaction_id, t.user_id, t.amount, t.description,
               c.category_name, t.transaction_time
        FROM transactions t
        LEFT JOIN category c ON t.category_id = c.category_id
        WHERE t.user_id = :1
    """
    params = [user_id]
    return execute_query(query, params)


def create_spark_df(data):
    # Create PySpark DataFrame from fetched Oracle data.
    spark = SparkSession.builder.appName("UserAnalytics").getOrCreate()

    schema = StructType([
        StructField("transaction_id", StringType(), True),
        StructField("user_id", StringType(), True),
        StructField("amount", FloatType(), True),
        StructField("description", StringType(), True),
        StructField("category_name", StringType(), True),
        StructField("transaction_time", TimestampType(), True)
    ])

    return spark.createDataFrame(data, schema)


def category_wise_analysis(df):
    # Aggregates total spending per category and plots.
    result = df.groupBy("category_name").sum("amount").toPandas()
    result.rename(columns={"sum(amount)": "total_amount"}, inplace=True)
    
    # Print table
    print(result.to_string(index=False))

    # Plotting
    plt.figure(figsize=(8, 5))
    bars = plt.bar(result['category_name'], result['total_amount'], color='#5F9EA0', alpha = 0.8)
    plt.xlabel("Category")
    plt.ylabel("Total Amount Spent")
    plt.title("Category-wise Spending", fontweight='bold')

    # Add value labels
    for bar in bars:
        height = bar.get_height()
        plt.text(bar.get_x() + bar.get_width()/2, height, f'{height:.2f}', ha='center', va='bottom')

    plt.tight_layout()

    show_plot = input("Do you want to see the plot? (y/n): ").strip().lower()
    if show_plot == 'y':
        plt.show()


def time_based_analysis(df, freq='month'):
    # Aggregate total spending over time and plot
    if freq == 'day':
        df_time = df.withColumn("weekday_num", dayofweek("transaction_time"))  # 1=Sunday
        day_name_udf = udf(lambda x: calendar.day_name[x-1], StringType())
        df_time = df_time.withColumn("day_name", day_name_udf(col("weekday_num")))
        group_col = "day_name"
    elif freq == 'week':
        df_time = df.withColumn("week", weekofyear("transaction_time"))
        df_time = df_time.withColumn("week_label", concat(lit("Week "), col("week")))
        group_col = "week_label"
    else:
        df_time = df.withColumn("month_num", month("transaction_time"))
        month_name_udf = udf(lambda x: calendar.month_name[x], StringType())
        df_time = df_time.withColumn("month_name", month_name_udf(col("month_num")))
        group_col = "month_name"

    result = df_time.groupBy(group_col).sum("amount").toPandas()
    result.rename(columns={"sum(amount)": "total_amount"}, inplace=True)

    # Print table
    print(result.to_string(index=False))

    # Plotting
    plt.figure(figsize=(8, 5))
    plt.plot(result[group_col], result['total_amount'], marker='o', linestyle='-', color='hotpink')
    for x, y in zip(result[group_col], result['total_amount']):
        plt.text(x, y + max(result['total_amount'])*0.02,  # small offset above the point
                f'{y:.2f}', ha='center', va='bottom', fontsize=8)
    plt.xlabel(freq.capitalize())
    plt.ylabel("Total Amount Spent")
    plt.title(f"Time-based Spending ({freq})", fontweight='bold')
    plt.grid(True)
    plt.tight_layout()

    show_plot = input("Do you want to see the plot? (y/n): ").strip().lower()
    if show_plot == 'y':
        plt.show()


def top_transactions(df, top_n=10):
    # Shows top N transactions by amount.
    result = df.orderBy("amount", ascending=False).limit(top_n).toPandas()
    
    # Print table
    print(result.to_string(index=False))

    # Plotting
    plt.figure(figsize=(8, 5))
    bars = plt.barh(result['transaction_id'], result['amount'], color="#21318B", alpha = 0.8)
    plt.xlabel("Amount")
    plt.ylabel("Transaction ID")
    plt.title(f"Top {top_n} Transactions by Amount", fontweight='bold')
    plt.gca().invert_yaxis()  # highest on top

    # Add value labels
    for bar in bars:
        width = bar.get_width()
        plt.text(width, bar.get_y() + bar.get_height()/2, f'{width:.2f}', ha='left', va='center')

    plt.tight_layout()
    show_plot = input("Do you want to see the plot? (y/n): ").strip().lower()
    if show_plot == 'y':
        plt.show()


def show_analysis(user_id):
    while True:
        print("\nSelect Analysis Type:")
        print("1. Category-wise Analysis")
        print("2. Time-based Spending Analysis")
        print("3. Top Transactions")
        print("4. Exit")

        choice = input("Enter choice (1-4): ").strip()

        df = None
        if choice=='1' or choice =='2' or choice =='3':
            df = create_spark_df(fetch_transactions(user_id))

        if choice == '1':
            print("\nCategory-wise Analysis:")
            category_wise_analysis(df)

        elif choice == '2':
            freq = input("Enter time frequency (day/week/month): ").strip().lower()
            if freq not in ['day', 'week', 'month']:
                print("Invalid frequency! Defaulting to month.")
                freq = 'month'
            print(f"\nTime-based Spending Analysis ({freq}):")
            time_based_analysis(df, freq=freq)

        elif choice == '3':
            try:
                top_n = int(input("Enter number of top transactions to show: ").strip())
            except ValueError:
                print("Invalid number! Showing top 10 by default.")
                top_n = 10
            print(f"\nTop {top_n} Transactions:")
            top_transactions(df, top_n=top_n)

        elif choice == '4':
            print("Exiting analytics. Goodbye!")
            break

        else:
            print("Invalid choice. Please enter 1-4.")

