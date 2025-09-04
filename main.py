from auth.auth import login
from transactions.view_transactions import view_uncategorized_transactions
from transactions.assign_category import assign_category
from transactions.history import view_category_history
from analytics.pyspark_analysis import show_analysis
from aws.aws_pipeline import aws_pipeline_flow

#aws sso login --profile vershha-sso
def main():
    print("Welcome to Transaction Categorizer!")

    user_id = login()
    if not user_id:
        print("Login failed. Exiting...")
        return
    while True:
        print("\n--- Main Menu ---")
        print("1. View Uncategorized Transactions")
        print("2. Assign Category")
        print("3. Show Category Change History")
        print("4. Show Analysis - Pyspark & matplotlib")
        print("5. AWS Pipleline Flow")
        print("6. Logout")

        choice = input("Enter your choice: ").strip()

        if choice == '1':
            view_uncategorized_transactions(user_id)
        elif choice == '2':
            assign_category(user_id)
        elif choice == '3':
            view_category_history(user_id)
        elif choice == '4':
            show_analysis(user_id)
        elif choice == '5':
            aws_pipeline_flow(user_id)
        elif choice == '6':
            print("Logging out. Goodbye!")
            break
        else:
            print("Invalid choice. Try again.")


if __name__ == "__main__":
    main()
