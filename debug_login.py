import os
from getpass import getpass
from dotenv import load_dotenv
from supabase import create_client

load_dotenv()

url = os.getenv("SUPABASE_URL")
key = os.getenv("SUPABASE_KEY")

client = create_client(url, key)

print("Supabase URL:", url)

email = input("Enter email: ").strip()
password = getpass("Enter password: ")

try:
    response = client.auth.sign_in_with_password({
        "email": email,
        "password": password
    })

    if response.session:
        print("Login successful!")
        print("User ID:", response.user.id)
    else:
        print("Login failed: No session returned.")

except Exception as e:
    print("Error Type:", type(e).__name__)
    print("Error Code:", getattr(e, "code", None))
    print("Error Message:", str(e))