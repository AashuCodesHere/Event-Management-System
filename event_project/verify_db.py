import mysql.connector

# Connect to MySQL
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root123",
    database="event_management"
)

cursor = db.cursor(dictionary=True)

# -----------------------------
# Insert Sample Data
# -----------------------------
# 1️⃣ Organizer
cursor.execute("INSERT INTO organizers (name, email, phone, organization) VALUES (%s, %s, %s, %s)",
               ("Alice Johnson", "alice@example.com", "1234567890", "Elite Events"))
# 2️⃣ Venue
cursor.execute("INSERT INTO venues (name, address, capacity) VALUES (%s, %s, %s)",
               ("Grand Hall", "123 Main Street", 500))
db.commit()

# Fetch IDs for relations
cursor.execute("SELECT organizer_id FROM organizers WHERE email=%s", ("alice@example.com",))
organizer_id = cursor.fetchone()['organizer_id']

cursor.execute("SELECT venue_id FROM venues WHERE name=%s", ("Grand Hall",))
venue_id = cursor.fetchone()['venue_id']

# 3️⃣ Event
cursor.execute("INSERT INTO events (name, organizer_id, venue_id, event_date, description) VALUES (%s, %s, %s, %s, %s)",
               ("Tech Conference", organizer_id, venue_id, "2026-03-15", "Annual tech conference."))
db.commit()

cursor.execute("SELECT event_id FROM events WHERE name=%s", ("Tech Conference",))
event_id = cursor.fetchone()['event_id']

# 4️⃣ User
cursor.execute("INSERT INTO users (name, email, phone) VALUES (%s, %s, %s)",
               ("Bob Smith", "bob@example.com", "9876543210"))
db.commit()

cursor.execute("SELECT user_id FROM users WHERE email=%s", ("bob@example.com",))
user_id = cursor.fetchone()['user_id']

# 5️⃣ Registration
cursor.execute("INSERT INTO registrations (user_id, event_id) VALUES (%s, %s)", (user_id, event_id))
db.commit()

# -----------------------------
# Print Table Contents
# -----------------------------
tables = ["organizers", "venues", "events", "users", "registrations"]

for table in tables:
    print(f"\n--- {table.upper()} ---")
    cursor.execute(f"SELECT * FROM {table}")
    rows = cursor.fetchall()
    for row in rows:
        print(row)

cursor.close()
db.close()