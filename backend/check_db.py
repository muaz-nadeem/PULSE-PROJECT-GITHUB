import sqlite3

conn = sqlite3.connect('pulse.db')
cursor = conn.cursor()

# Check tables
cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
tables = cursor.fetchall()
print("Tables:", [t[0] for t in tables])

# Check tasks
cursor.execute("SELECT COUNT(*) FROM tasks")
task_count = cursor.fetchone()[0]
print(f"\nTasks count: {task_count}")

if task_count > 0:
    cursor.execute("SELECT id, title, user_id, created_at FROM tasks LIMIT 5")
    tasks = cursor.fetchall()
    print("\nSample tasks:")
    for task in tasks:
        print(f"  ID: {task[0]}, Title: {task[1]}, User: {task[2]}, Created: {task[3]}")

# Check users
cursor.execute("SELECT COUNT(*) FROM users")
user_count = cursor.fetchone()[0]
print(f"\nUsers count: {user_count}")

if user_count > 0:
    cursor.execute("SELECT id, email, name FROM users LIMIT 5")
    users = cursor.fetchall()
    print("\nUsers:")
    for user in users:
        print(f"  ID: {user[0]}, Email: {user[1]}, Name: {user[2]}")

conn.close()


