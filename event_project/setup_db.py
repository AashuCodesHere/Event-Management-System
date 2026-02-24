import mysql.connector

# Connect to MySQL server (change password if needed)
conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root123"
)
cursor = conn.cursor()

# Drop database if it exists
cursor.execute("DROP DATABASE IF EXISTS event_management")
print("Old database dropped (if it existed)")

# Create fresh database
cursor.execute("CREATE DATABASE event_management")
print("Database created")
cursor.execute("USE event_management")

# 1️⃣ Organizers table
cursor.execute("""
CREATE TABLE organizers (
    organizer_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20),
    organization VARCHAR(100)
) ENGINE=InnoDB
""")

# 2️⃣ Venues table
cursor.execute("""
CREATE TABLE venues (
    venue_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    address VARCHAR(255) NOT NULL,
    capacity INT NOT NULL
) ENGINE=InnoDB
""")

# 3️⃣ Users table
cursor.execute("""
CREATE TABLE users (
    user_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    phone VARCHAR(20),
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
) ENGINE=InnoDB
""")

# 4️⃣ Events table
cursor.execute("""
CREATE TABLE events (
    event_id INT AUTO_INCREMENT PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    organizer_id INT NOT NULL,
    venue_id INT NOT NULL,
    event_date DATE NOT NULL,
    description TEXT,
    FOREIGN KEY (organizer_id) REFERENCES organizers(organizer_id) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (venue_id) REFERENCES venues(venue_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB
""")

# 5️⃣ Registrations table
cursor.execute("""
CREATE TABLE registrations (
    registration_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    event_id INT NOT NULL,
    registration_date DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (event_id) REFERENCES events(event_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB
""")

# 6️⃣ Customer bookings (public booking requests)
cursor.execute("""
CREATE TABLE customer_bookings (
    booking_id INT AUTO_INCREMENT PRIMARY KEY,
    user_id INT NOT NULL,
    organizer_id INT NOT NULL,
    event_type VARCHAR(100) NOT NULL,
    preferred_date DATE NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(user_id) ON DELETE CASCADE ON UPDATE CASCADE,
    FOREIGN KEY (organizer_id) REFERENCES organizers(organizer_id) ON DELETE CASCADE ON UPDATE CASCADE
) ENGINE=InnoDB
""")

print("All tables created successfully!")

# ----------------------------------------
# Insert sample data for demo
# ----------------------------------------

# Organizers
organizers_data = [
    ("Elite Events", "elite@events.com", "9876543210", "Elite Event Planners"),
    ("Grand Weddings", "grand@weddings.com", "9876500011", "Grand Wedding Co."),
    ("Corporate Connect", "info@corpconnect.com", "9822334455", "Corporate Connect"),
    ("Starline Productions", "hello@starline.com", "9811122233", "Starline Productions"),
    ("Celebration Hub", "team@celebrationhub.com", "9898989898", "Celebration Hub"),
    ("City Lights Events", "contact@citylights.com", "9777665544", "City Lights Events"),
]
cursor.executemany(
    "INSERT INTO organizers (name, email, phone, organization) VALUES (%s, %s, %s, %s)",
    organizers_data,
)

# Venues
venues_data = [
    ("Grand Ballroom", "Downtown Avenue 12, City Center", 300),
    ("Skyline Terrace", "Rooftop, Tower 5, Business District", 150),
    ("Lakeside Pavilion", "Lakeview Road 44, Riverside", 200),
    ("Heritage Hall", "Old Town Street 9", 250),
    ("Conference Hub A", "Tech Park Block B", 120),
    ("Open Air Arena", "Greenfield Grounds", 500),
]
cursor.executemany(
    "INSERT INTO venues (name, address, capacity) VALUES (%s, %s, %s)",
    venues_data,
)

# Users (clients/attendees)
users_data = [
    ("Alice Johnson", "alice@example.com", "9000011111"),
    ("Bob Smith", "bob@example.com", "9000022222"),
    ("Charlie Lee", "charlie@example.com", "9000033333"),
    ("Diana Patel", "diana@example.com", "9000044444"),
    ("Ethan Brown", "ethan@example.com", "9000055555"),
    ("Fatima Khan", "fatima@example.com", "9000066666"),
]
cursor.executemany(
    "INSERT INTO users (name, email, phone) VALUES (%s, %s, %s)",
    users_data,
)

# Events (assume organizer_ids 1-3 and venue_ids 1-3 exist)
events_data = [
    ("Winter Gala", 1, 1, "2026-12-10", "Formal winter celebration with live music."),
    ("Tech Conference 2026", 3, 5, "2026-09-05", "Annual technology conference for professionals."),
    ("City Music Fest", 4, 6, "2026-08-20", "Outdoor music festival with multiple artists."),
    ("Startup Pitch Night", 3, 5, "2026-07-15", "Pitch event for early-stage startups."),
    ("Royal Wedding Showcase", 2, 2, "2026-11-01", "Wedding-themed showcase with decor and catering."),
    ("Leadership Workshop", 3, 5, "2026-06-25", "Workshop focused on team leadership skills."),
]
cursor.executemany(
    "INSERT INTO events (name, organizer_id, venue_id, event_date, description) "
    "VALUES (%s, %s, %s, %s, %s)",
    events_data,
)

# Registrations (link users to events)
registrations_data = [
    (1, 1),
    (2, 1),
    (3, 2),
    (4, 3),
    (5, 4),
    (6, 5),
]
cursor.executemany(
    "INSERT INTO registrations (user_id, event_id) VALUES (%s, %s)",
    registrations_data,
)

# Customer bookings (public booking requests)
bookings_data = [
    (1, 1, "Wedding", "2026-05-18"),
    (2, 2, "Birthday Party", "2026-04-10"),
    (3, 3, "Corporate Conference", "2026-09-12"),
    (4, 4, "Concert / Show", "2026-08-05"),
    (5, 5, "Workshop / Seminar", "2026-07-02"),
    (6, 6, "Other", "2026-10-20"),
]
cursor.executemany(
    "INSERT INTO customer_bookings (user_id, organizer_id, event_type, preferred_date) "
    "VALUES (%s, %s, %s, %s)",
    bookings_data,
)

conn.commit()
print("Sample data inserted successfully!")

cursor.close()
conn.close()