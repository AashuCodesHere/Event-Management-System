from flask import Flask, render_template, request, redirect, url_for
import mysql.connector

app = Flask(__name__)

# -----------------------------
# MySQL Database Connection
# -----------------------------
db = mysql.connector.connect(
    host="localhost",
    user="root",
    password="root123",   # your MySQL password
    database="event_management"
)

cursor = db.cursor(dictionary=True)

# -----------------------------
# Home Page
# -----------------------------
@app.route('/')
def index():
    # Basic counts for stats on home page
    cursor.execute("SELECT COUNT(*) AS c FROM users")
    users_count = cursor.fetchone()["c"]

    cursor.execute("SELECT COUNT(*) AS c FROM events")
    events_count = cursor.fetchone()["c"]

    cursor.execute("SELECT COUNT(*) AS c FROM venues")
    venues_count = cursor.fetchone()["c"]

    cursor.execute("SELECT COUNT(*) AS c FROM organizers")
    organizers_count = cursor.fetchone()["c"]

    # Simple upcoming events list (next few events by date)
    cursor.execute(
        """
        SELECT e.*, o.name AS organizer_name, v.name AS venue_name
        FROM events e
        LEFT JOIN organizers o ON e.organizer_id = o.organizer_id
        LEFT JOIN venues v ON e.venue_id = v.venue_id
        ORDER BY e.event_date ASC
        LIMIT 3
        """
    )
    upcoming_events = cursor.fetchall()

    return render_template(
        "index.html",
        users_count=users_count,
        events_count=events_count,
        venues_count=venues_count,
        organizers_count=organizers_count,
        upcoming_events=upcoming_events,
    )

# -----------------------------
# ORGANIZERS
# -----------------------------
@app.route('/add_organizer', methods=['GET', 'POST'])
def add_organizer():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        organization = request.form['organization']

        cursor.execute("""
            INSERT INTO organizers (name, email, phone, organization)
            VALUES (%s, %s, %s, %s)
        """, (name, email, phone, organization))
        db.commit()
        return redirect(url_for('add_organizer'))

    cursor.execute("SELECT * FROM organizers")
    organizers = cursor.fetchall()
    return render_template('add_organizer.html', organizers=organizers)

# -----------------------------
# VENUES
# -----------------------------
@app.route('/add_venue', methods=['GET', 'POST'])
def add_venue():
    if request.method == 'POST':
        name = request.form['name']
        address = request.form['address']
        capacity = request.form['capacity']

        cursor.execute("""
            INSERT INTO venues (name, address, capacity)
            VALUES (%s, %s, %s)
        """, (name, address, capacity))
        db.commit()
        return redirect(url_for('add_venue'))

    cursor.execute("SELECT * FROM venues")
    venues = cursor.fetchall()
    return render_template('add_venue.html', venues=venues)

# -----------------------------
# EVENTS
# -----------------------------
@app.route('/add_event', methods=['GET', 'POST'])
def add_event():
    cursor.execute("SELECT * FROM organizers")
    organizers = cursor.fetchall()
    cursor.execute("SELECT * FROM venues")
    venues = cursor.fetchall()

    if request.method == 'POST':
        name = request.form['name']
        organizer_id = request.form['organizer_id']
        venue_id = request.form['venue_id']
        event_date = request.form['event_date']
        description = request.form['description']

        cursor.execute("""
            INSERT INTO events (name, organizer_id, venue_id, event_date, description)
            VALUES (%s, %s, %s, %s, %s)
        """, (name, organizer_id, venue_id, event_date, description))
        db.commit()
        return redirect(url_for('add_event'))

    cursor.execute("""
        SELECT e.*, o.name AS organizer_name, v.name AS venue_name
        FROM events e
        LEFT JOIN organizers o ON e.organizer_id = o.organizer_id
        LEFT JOIN venues v ON e.venue_id = v.venue_id
    """)
    events = cursor.fetchall()
    return render_template('add_event.html', events=events, organizers=organizers, venues=venues)

# -----------------------------
# USERS
# -----------------------------
@app.route('/add_user', methods=['GET', 'POST'])
def add_user():
    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']

        cursor.execute("""
            INSERT INTO users (name, email, phone)
            VALUES (%s, %s, %s)
        """, (name, email, phone))
        db.commit()
        return redirect(url_for('add_user'))

    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    return render_template('add_user.html', users=users)

# -----------------------------
# REGISTRATIONS
# -----------------------------
@app.route('/register_user', methods=['GET', 'POST'])
def register_user():
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()
    cursor.execute("SELECT * FROM events")
    events = cursor.fetchall()

    if request.method == 'POST':
        user_id = request.form['user_id']
        event_id = request.form['event_id']

        cursor.execute("""
            INSERT INTO registrations (user_id, event_id)
            VALUES (%s, %s)
        """, (user_id, event_id))
        db.commit()
        return redirect(url_for('register_user'))

    cursor.execute("""
        SELECT r.registration_id, u.name AS user_name, e.name AS event_name, r.registration_date
        FROM registrations r
        JOIN users u ON r.user_id = u.user_id
        JOIN events e ON r.event_id = e.event_id
    """)
    registrations = cursor.fetchall()

    return render_template('register_user.html', users=users, events=events, registrations=registrations)


# -----------------------------
# CUSTOMER BOOKINGS (public booking form)
# -----------------------------
@app.route('/book_event', methods=['GET', 'POST'])
def book_event():
    # Organizers available to choose from
    cursor.execute("SELECT * FROM organizers")
    organizers = cursor.fetchall()

    if request.method == 'POST':
        name = request.form['name']
        email = request.form['email']
        phone = request.form['phone']
        event_type = request.form['event_type']
        preferred_date = request.form['preferred_date']
        organizer_id = request.form['organizer_id']

        # Ensure user exists (by email)
        cursor.execute("SELECT user_id FROM users WHERE email = %s", (email,))
        existing = cursor.fetchone()
        if existing:
            user_id = existing['user_id']
        else:
            cursor.execute(
                """
                INSERT INTO users (name, email, phone)
                VALUES (%s, %s, %s)
                """,
                (name, email, phone),
            )
            db.commit()
            user_id = cursor.lastrowid

        # Create booking entry
        cursor.execute(
            """
            INSERT INTO customer_bookings (user_id, organizer_id, event_type, preferred_date)
            VALUES (%s, %s, %s, %s)
            """,
            (user_id, organizer_id, event_type, preferred_date),
        )
        db.commit()
        return redirect(url_for('book_event'))

    # Show existing bookings (for demo/admin view)
    cursor.execute(
        """
        SELECT b.booking_id,
               u.name AS user_name,
               u.email,
               u.phone,
               b.event_type,
               b.preferred_date,
               b.created_at,
               o.name AS organizer_name
        FROM customer_bookings b
        JOIN users u ON b.user_id = u.user_id
        JOIN organizers o ON b.organizer_id = o.organizer_id
        ORDER BY b.created_at DESC
        """
    )
    bookings = cursor.fetchall()

    return render_template('book_event.html', organizers=organizers, bookings=bookings)


# -----------------------------
# Run the Flask App
# -----------------------------
if __name__ == '__main__':
    app.run(debug=True)