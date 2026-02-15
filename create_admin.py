import bcrypt
from sqlalchemy import create_engine, text
from dotenv import load_dotenv
import os

load_dotenv()
DB_URL = os.getenv("DB_URL")

def create_admin():
    if not DB_URL:
        print("Error: DB_URL not found in .env")
        return

    engine = create_engine(DB_URL)
    
    # CHANGE THESE TO YOUR DESIRED CREDENTIALS
    username = "admin"
    password = "police123" 
    
    # Hash the password
    hashed = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt())
    
    try:
        with engine.connect() as conn:
            conn.execute(text("""
                INSERT INTO users (username, password_hash, full_name, role)
                VALUES (:u, :p, :f, :r)
                ON CONFLICT (username) DO NOTHING
            """), {"u": username, "p": hashed.decode('utf-8'), "f": "System Admin", "r": "Admin"})
            conn.commit()
        print(f"User '{username}' created successfully.")
    except Exception as e:
        print(f"Error: {e}")

if __name__ == "__main__":
    create_admin()  