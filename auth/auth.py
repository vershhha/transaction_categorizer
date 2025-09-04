from database.db_oracle import execute_query
import pwinput

def login(max_attempts=3):
    attempts = 0

    while attempts < max_attempts:
        user_id = input("Enter User ID: ").strip()
        password = pwinput.pwinput(prompt='Enter Password: ', mask='*').strip()

        query = """
            SELECT user_id, password, is_verified FROM users WHERE user_id = :1
        """
        result = execute_query(query, [user_id])

        if not result:
            print("User ID not found. Please try again.")
            attempts += 1
            continue

        db_userId, stored_password, is_verified = result[0]

        if password != stored_password:
            print("Incorrect password. Please try again.")
            attempts += 1
            continue

        if is_verified != 'Y':
            print("User not verified. Please contact the administrator.")
            return None

        print(f"Login successful. Welcome, {db_userId}!")
        return db_userId

    print("Maximum login attempts exceeded. Exiting.")
    return None

