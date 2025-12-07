"""
Migration script to add onboarding_completed column to users table
"""
import sqlite3
import os

# Path to database
db_path = "pulse.db"

if not os.path.exists(db_path):
    print(f"Database file {db_path} not found!")
    exit(1)

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    
    # Check if column already exists
    cursor.execute("PRAGMA table_info(users)")
    columns = [column[1] for column in cursor.fetchall()]
    
    if "onboarding_completed" in columns:
        print("Column 'onboarding_completed' already exists. No migration needed.")
    else:
        # Add the column with default value False
        cursor.execute("ALTER TABLE users ADD COLUMN onboarding_completed BOOLEAN DEFAULT 0")
        
        # Update existing users to have onboarding_completed = True (so they don't see onboarding again)
        cursor.execute("UPDATE users SET onboarding_completed = 1 WHERE onboarding_completed IS NULL")
        
        conn.commit()
        print("Successfully added 'onboarding_completed' column to users table!")
        print("Existing users have been set to onboarding_completed = True")
    
    conn.close()
    print("Migration completed successfully!")
    
except sqlite3.Error as e:
    print(f"Database error: {e}")
    exit(1)
except Exception as e:
    print(f"Error: {e}")
    exit(1)


