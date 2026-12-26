# ==============================================================================
# Runbhoomi Ticket Booking System - Flask Backend (app.py)
# ==============================================================================
# This file contains:
#   1. Flask app configuration
#   2. SQLite database connection and table creation
#   3. Sample seed data (default admin, demo user, and events)
#   4. Helper functions (login check, ticket ID generator)
#   5. All web routes (User, Booking, Payment, Tickets, Admin)
# ==============================================================================

import os
import random
import sqlite3
from datetime import datetime
from functools import wraps

from flask import (
    Flask,
    Response,
    flash,
    redirect,
    render_template,
    request,
    session,
    url_for,
)
from werkzeug.security import check_password_hash, generate_password_hash

# ------------------------------------------------------------------------------
# 1. Flask App Configuration
# ------------------------------------------------------------------------------
app = Flask(__name__)

# Secret key is used by Flask to keep user login sessions safe.
app.secret_key = "runbhoomi-secret-key-for-college-project"

# Path to SQLite database file inside the same project folder.
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "database.db")


# ------------------------------------------------------------------------------
# 2. Database Helper Functions
# ------------------------------------------------------------------------------
def get_db_connection():
    """Open a connection to the SQLite database and return rows like dicts."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    # Enable foreign key support in SQLite.
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create database tables and insert sample data if the database is empty."""
    conn = get_db_connection()
    cursor = conn.cursor()

    # Users Table: stores normal users and admins.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            password TEXT NOT NULL,
            role TEXT DEFAULT 'user',
            created_at TEXT DEFAULT CURRENT_TIMESTAMP
        )
    """)

    # Events Table: stores Movie, Train, Bus, and College Events.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS events (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            category TEXT NOT NULL,
            venue TEXT NOT NULL,
            event_date TEXT NOT NULL,
            event_time TEXT NOT NULL,
            price REAL NOT NULL,
            total_seats INTEGER NOT NULL,
            available_seats INTEGER NOT NULL,
            description TEXT DEFAULT ''
        )
    """)

    # Bookings Table: stores every ticket booked by users.
    cursor.execute("""
        CREATE TABLE IF NOT EXISTS bookings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            ticket_id TEXT UNIQUE NOT NULL,
            user_id INTEGER NOT NULL,
            event_id INTEGER NOT NULL,
            seats_booked INTEGER NOT NULL,
            seat_numbers TEXT NOT NULL,
            total_price REAL NOT NULL,
            payment_method TEXT NOT NULL,
            payment_status TEXT DEFAULT 'Paid',
            booking_status TEXT DEFAULT 'Confirmed',
            booked_at TEXT DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id),
            FOREIGN KEY (event_id) REFERENCES events (id)
        )
    """)

    # Insert default Admin account using environment variables (safe for GitHub/Render).
    admin_email = os.environ.get("ADMIN_EMAIL", "maheshbellale02@gmail.com").strip().lower()
    admin_password = os.environ.get("ADMIN_PASSWORD", "admin123")
    admin_exists = cursor.execute(
        "SELECT id FROM users WHERE email = ?", (admin_email,)
    ).fetchone()
    if not admin_exists:
        cursor.execute(
            "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
            (
                "Admin User",
                admin_email,
                generate_password_hash(admin_password),
                "admin",
            ),
        )

    # Insert default Student Demo account if it does not exist.
    demo_exists = cursor.execute(
        "SELECT id FROM users WHERE email = ?", ("student@runbhoomi.com",)
    ).fetchone()
    if not demo_exists:
        cursor.execute(
            "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
            (
                "Rahul Sharma",
                "student@runbhoomi.com",
                generate_password_hash("student123"),
                "user",
            ),
        )

    # Insert sample events if the events table is empty.
    event_count = cursor.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    if event_count == 0:
        sample_events = [
            (
                "Interstellar Re-Release (IMAX)",
                "Movie",
                "PVR Orion Mall, Screen 1",
                "2026-12-28",
                "06:30 PM",
                350.0,
                40,
                40,
                "Experience Christopher Nolan's sci-fi masterpiece on the giant IMAX screen.",
            ),
            (
                "Chhaava: Special Evening Show",
                "Movie",
                "INOX Central Plaza, Audi 3",
                "2026-12-29",
                "08:00 PM",
                250.0,
                40,
                40,
                "Historical action drama evening screening with Dolby Atmos sound.",
            ),
            (
                "Rajdhani Express (Mumbai to Delhi)",
                "Train",
                "Mumbai Central - Platform 2",
                "2026-12-30",
                "05:00 PM",
                1450.0,
                40,
                40,
                "Fast AC 3-Tier express train with meals included.",
            ),
            (
                "Vande Bharat Express (Pune to Mumbai)",
                "Train",
                "Pune Junction - Platform 1",
                "2026-12-31",
                "07:15 AM",
                890.0,
                40,
                40,
                "High-speed chair car journey with Wi-Fi and refreshments.",
            ),
            (
                "Volvo AC Sleeper (Nagpur to Pune)",
                "Bus",
                "Ganeshpeth Bus Stand, Bay 4",
                "2026-12-28",
                "09:30 PM",
                950.0,
                32,
                32,
                "Overnight luxury AC sleeper coach with charging points and blankets.",
            ),
            (
                "Shivneri AC Seater (Mumbai to Nashik)",
                "Bus",
                "Dadar East Bus Depot",
                "2026-12-29",
                "06:00 AM",
                520.0,
                32,
                32,
                "Comfortable morning AC highway bus service.",
            ),
            (
                "Runbhoomi Annual Fest - DJ Night",
                "College Event",
                "Main Campus Open Ground",
                "2027-01-05",
                "07:00 PM",
                199.0,
                50,
                50,
                "Annual college cultural fest featuring live bands and DJ performance.",
            ),
            (
                "TechNova 2027 Hackathon Pass",
                "College Event",
                "Seminar Hall B, Engineering Block",
                "2027-01-10",
                "09:00 AM",
                150.0,
                40,
                40,
                "24-hour coding competition with workshops, snacks, and certificates.",
            ),
        ]
        cursor.executemany(
            """
            INSERT INTO events
            (title, category, venue, event_date, event_time, price, total_seats, available_seats, description)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            sample_events,
        )

    conn.commit()
    conn.close()


def generate_ticket_id(conn):
    """Generate a unique Ticket ID in the format RB-XXXX (4 random digits)."""
    while True:
        random_number = random.randint(1000, 9999)
        ticket_id = f"RB-{random_number}"
        existing = conn.execute(
            "SELECT id FROM bookings WHERE ticket_id = ?", (ticket_id,)
        ).fetchone()
        if not existing:
            return ticket_id


# ------------------------------------------------------------------------------
# 3. Decorators to Protect Login-Only and Admin-Only Pages
# ------------------------------------------------------------------------------
def login_required(view_function):
    """Redirect users to the login page if they are not logged in."""
    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first to continue.", "warning")
            return redirect(url_for("login"))
        return view_function(*args, **kwargs)

    return wrapped_view


def admin_required(view_function):
    """Allow access only to users with role = 'admin'."""
    @wraps(view_function)
    def wrapped_view(*args, **kwargs):
        if "user_id" not in session or session.get("role") != "admin":
            flash("Admin access required. Please login as Admin.", "danger")
            return redirect(url_for("admin_login"))
        return view_function(*args, **kwargs)

    return wrapped_view


# ------------------------------------------------------------------------------
# 4. Home Page Route (with Search and Category Filter)
# ------------------------------------------------------------------------------
@app.route("/")
def index():
    search_query = request.args.get("search", "").strip()
    selected_category = request.args.get("category", "All").strip()

    conn = get_db_connection()

    # Build SQL query dynamically based on search text and category filter.
    sql = "SELECT * FROM events WHERE 1=1"
    params = []

    if search_query:
        sql += " AND (title LIKE ? OR venue LIKE ? OR category LIKE ?)"
        like_term = f"%{search_query}%"
        params.extend([like_term, like_term, like_term])

    if selected_category and selected_category != "All":
        sql += " AND category = ?"
        params.append(selected_category)

    sql += " ORDER BY event_date ASC, id DESC"
    events = conn.execute(sql, params).fetchall()

    # Count total events for quick dashboard badges on the home page.
    categories = ["All", "Movie", "Train", "Bus", "College Event"]
    total_events_count = conn.execute("SELECT COUNT(*) FROM events").fetchone()[0]
    conn.close()

    return render_template(
        "index.html",
        events=events,
        categories=categories,
        selected_category=selected_category,
        search_query=search_query,
        total_events_count=total_events_count,
    )


# ------------------------------------------------------------------------------
# 5. User Authentication Routes (Register, Login, Logout)
# ------------------------------------------------------------------------------
@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")

        # Basic form validation.
        if not name or not email or not password:
            flash("All fields are required.", "danger")
            return render_template("register.html")

        if len(password) < 6:
            flash("Password must be at least 6 characters long.", "danger")
            return render_template("register.html")

        if password != confirm_password:
            flash("Passwords do not match.", "danger")
            return render_template("register.html")

        conn = get_db_connection()
        existing_user = conn.execute(
            "SELECT id FROM users WHERE email = ?", (email,)
        ).fetchone()

        if existing_user:
            conn.close()
            flash("An account with this email already exists. Please login.", "warning")
            return redirect(url_for("login"))

        # Save user with hashed password inside SQLite database.
        hashed_password = generate_password_hash(password)
        conn.execute(
            "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, 'user')",
            (name, email, hashed_password),
        )
        conn.commit()
        conn.close()

        flash("Registration successful! Please login with your account.", "success")
        return redirect(url_for("login"))

    return render_template("register.html")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE email = ?", (email,)
        ).fetchone()
        conn.close()

        # Verify user exists and password matches the stored hash.
        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["user_email"] = user["email"]
            session["role"] = user["role"]

            flash(f"Welcome back, {user['name']}!", "success")

            if user["role"] == "admin":
                return redirect(url_for("admin_dashboard"))
            return redirect(url_for("index"))

        flash("Invalid email or password. Please try again.", "danger")

    return render_template("login.html")


@app.route("/logout")
def logout():
    session.clear()
    flash("You have been logged out successfully.", "info")
    return redirect(url_for("index"))


# ------------------------------------------------------------------------------
# 6. Booking & Payment Simulation Routes
# ------------------------------------------------------------------------------
@app.route("/booking/<int:event_id>")
@login_required
def booking_page(event_id):
    conn = get_db_connection()
    event = conn.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()

    if not event:
        conn.close()
        flash("Event not found.", "danger")
        return redirect(url_for("index"))

    # Collect already booked seat labels for this event (only Confirmed bookings).
    booked_rows = conn.execute(
        """
        SELECT seat_numbers FROM bookings
        WHERE event_id = ? AND booking_status = 'Confirmed'
        """,
        (event_id,),
    ).fetchall()
    conn.close()

    booked_seats = set()
    for row in booked_rows:
        for seat in row["seat_numbers"].split(","):
            clean_seat = seat.strip()
            if clean_seat:
                booked_seats.add(clean_seat)

    # Create seat map labels (e.g., A1..A8, B1..B8, ...) based on total_seats.
    seats_per_row = 8
    seat_labels = []
    for i in range(event["total_seats"]):
        row_letter = chr(ord("A") + (i // seats_per_row))
        col_number = (i % seats_per_row) + 1
        seat_labels.append(f"{row_letter}{col_number}")

    return render_template(
        "booking.html",
        event=event,
        seat_labels=seat_labels,
        booked_seats=booked_seats,
        seats_per_row=seats_per_row,
    )


@app.route("/book", methods=["POST"])
@login_required
def confirm_booking():
    event_id = request.form.get("event_id", type=int)
    selected_seats_raw = request.form.get("selected_seats", "").strip()
    payment_method = request.form.get("payment_method", "UPI").strip()

    if not event_id or not selected_seats_raw:
        flash("Please select at least one seat to book.", "danger")
        return redirect(url_for("index"))

    if payment_method not in ("Card", "UPI"):
        payment_method = "UPI"

    # Clean list of selected seat names and remove duplicates.
    selected_seats = []
    for s in selected_seats_raw.split(","):
        seat_name = s.strip().upper()
        if seat_name and seat_name not in selected_seats:
            selected_seats.append(seat_name)

    seats_count = len(selected_seats)
    if seats_count == 0:
        flash("Please select at least one seat.", "danger")
        return redirect(url_for("booking_page", event_id=event_id))

    conn = get_db_connection()
    event = conn.execute("SELECT * FROM events WHERE id = ?", (event_id,)).fetchone()

    if not event:
        conn.close()
        flash("Event not found.", "danger")
        return redirect(url_for("index"))

    if event["available_seats"] < seats_count:
        conn.close()
        flash("Not enough available seats left for this event.", "danger")
        return redirect(url_for("booking_page", event_id=event_id))

    # Double-check none of the selected seats were already booked.
    booked_rows = conn.execute(
        """
        SELECT seat_numbers FROM bookings
        WHERE event_id = ? AND booking_status = 'Confirmed'
        """,
        (event_id,),
    ).fetchall()
    already_booked = set()
    for row in booked_rows:
        for seat in row["seat_numbers"].split(","):
            already_booked.add(seat.strip().upper())

    conflict = [seat for seat in selected_seats if seat in already_booked]
    if conflict:
        conn.close()
        flash(
            f"Seat(s) {', '.join(conflict)} are already booked. Please choose other seats.",
            "danger",
        )
        return redirect(url_for("booking_page", event_id=event_id))

    # Calculate total price and generate Ticket ID (RB-XXXX).
    total_price = round(seats_count * float(event["price"]), 2)
    ticket_id = generate_ticket_id(conn)
    booked_at = datetime.now().strftime("%Y-%m-%d %H:%M")

    # Save booking into database.
    conn.execute(
        """
        INSERT INTO bookings
        (ticket_id, user_id, event_id, seats_booked, seat_numbers, total_price, payment_method, payment_status, booking_status, booked_at)
        VALUES (?, ?, ?, ?, ?, ?, ?, 'Paid', 'Confirmed', ?)
        """,
        (
            ticket_id,
            session["user_id"],
            event_id,
            seats_count,
            ", ".join(selected_seats),
            total_price,
            payment_method,
            booked_at,
        ),
    )

    # Reduce available seats in events table.
    conn.execute(
        "UPDATE events SET available_seats = available_seats - ? WHERE id = ?",
        (seats_count, event_id),
    )

    conn.commit()
    conn.close()

    flash(
        f"Payment Successful via {payment_method}! Ticket Confirmed: {ticket_id}",
        "success",
    )
    return redirect(url_for("my_tickets", new=ticket_id))


# ------------------------------------------------------------------------------
# 7. My Tickets Page (View, Download, Cancel)
# ------------------------------------------------------------------------------
@app.route("/my-tickets")
@login_required
def my_tickets():
    new_ticket_id = request.args.get("new", "")
    conn = get_db_connection()

    # Join bookings with events to display complete ticket details.
    bookings = conn.execute(
        """
        SELECT
            b.*,
            e.title AS event_title,
            e.category AS event_category,
            e.venue AS event_venue,
            e.event_date AS event_date,
            e.event_time AS event_time
        FROM bookings b
        JOIN events e ON b.event_id = e.id
        WHERE b.user_id = ?
        ORDER BY b.id DESC
        """,
        (session["user_id"],),
    ).fetchall()
    conn.close()

    return render_template(
        "my_tickets.html", bookings=bookings, new_ticket_id=new_ticket_id
    )


@app.route("/download-ticket/<ticket_id>")
@login_required
def download_ticket(ticket_id):
    """Download a formatted ticket receipt as a clean text file."""
    conn = get_db_connection()
    booking = conn.execute(
        """
        SELECT
            b.*,
            u.name AS user_name,
            u.email AS user_email,
            e.title AS event_title,
            e.category AS event_category,
            e.venue AS event_venue,
            e.event_date AS event_date,
            e.event_time AS event_time
        FROM bookings b
        JOIN users u ON b.user_id = u.id
        JOIN events e ON b.event_id = e.id
        WHERE b.ticket_id = ? AND (b.user_id = ? OR ? = 'admin')
        """,
        (ticket_id, session["user_id"], session.get("role")),
    ).fetchone()
    conn.close()

    if not booking:
        flash("Ticket not found or access denied.", "danger")
        return redirect(url_for("my_tickets"))

    ticket_text = f"""========================================================
           RUNBHOOMI TICKET BOOKING SYSTEM
                  OFFICIAL E-TICKET
========================================================
Ticket ID      : {booking['ticket_id']}
Booking Status : {booking['booking_status']}
Booked On      : {booking['booked_at']}
--------------------------------------------------------
Passenger/User : {booking['user_name']} ({booking['user_email']})
Event Name     : {booking['event_title']}
Category       : {booking['event_category']}
Venue          : {booking['event_venue']}
Date & Time    : {booking['event_date']} | {booking['event_time']}
--------------------------------------------------------
Seats Booked   : {booking['seats_booked']}
Seat Numbers   : {booking['seat_numbers']}
Payment Method : {booking['payment_method']} ({booking['payment_status']})
Total Amount   : Rs. {booking['total_price']:.2f}
========================================================
    Thank you for booking with Runbhoomi!
    Please carry this Ticket ID to the venue.
========================================================
"""
    return Response(
        ticket_text,
        mimetype="text/plain",
        headers={"Content-Disposition": f"attachment; filename={ticket_id}.txt"},
    )


@app.route("/cancel-ticket/<int:booking_id>", methods=["POST"])
@login_required
def cancel_ticket(booking_id):
    conn = get_db_connection()
    booking = conn.execute(
        "SELECT * FROM bookings WHERE id = ? AND user_id = ?",
        (booking_id, session["user_id"]),
    ).fetchone()

    if not booking:
        conn.close()
        flash("Ticket not found.", "danger")
        return redirect(url_for("my_tickets"))

    if booking["booking_status"] == "Cancelled":
        conn.close()
        flash("This ticket is already cancelled.", "warning")
        return redirect(url_for("my_tickets"))

    # Mark ticket as Cancelled.
    conn.execute(
        "UPDATE bookings SET booking_status = 'Cancelled' WHERE id = ?",
        (booking_id,),
    )

    # Return the cancelled seats back to the event's available_seats count.
    conn.execute(
        "UPDATE events SET available_seats = available_seats + ? WHERE id = ?",
        (booking["seats_booked"], booking["event_id"]),
    )

    conn.commit()
    conn.close()

    flash(
        f"Ticket {booking['ticket_id']} cancelled. {booking['seats_booked']} seat(s) returned.",
        "info",
    )
    return redirect(url_for("my_tickets"))


# ------------------------------------------------------------------------------
# 8. Admin Login & Admin Panel Routes (Handle Everyone: Users, Events, Bookings)
# ------------------------------------------------------------------------------
@app.route("/admin/login", methods=["GET", "POST"])
def admin_login():
    """Dedicated login page for Admin to manage all users, events, and bookings."""
    if session.get("role") == "admin":
        return redirect(url_for("admin_dashboard"))

    if request.method == "POST":
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        conn = get_db_connection()
        user = conn.execute(
            "SELECT * FROM users WHERE email = ? AND role = 'admin'", (email,)
        ).fetchone()
        conn.close()

        if user and check_password_hash(user["password"], password):
            session["user_id"] = user["id"]
            session["user_name"] = user["name"]
            session["user_email"] = user["email"]
            session["role"] = user["role"]
            flash(f"Welcome Admin, {user['name']}!", "success")
            return redirect(url_for("admin_dashboard"))

        flash("Invalid admin email or password.", "danger")

    return render_template("login.html", is_admin_login=True)


@app.route("/admin")
@admin_required
def admin_dashboard():
    conn = get_db_connection()

    events = conn.execute("SELECT * FROM events ORDER BY id DESC").fetchall()

    # Fetch all registered users with their total bookings count.
    users = conn.execute(
        """
        SELECT
            u.id, u.name, u.email, u.role, u.created_at,
            COUNT(b.id) AS total_bookings
        FROM users u
        LEFT JOIN bookings b ON u.id = b.user_id
        GROUP BY u.id
        ORDER BY u.role ASC, u.id DESC
        """
    ).fetchall()

    # Fetch all bookings joined with user and event info.
    bookings = conn.execute(
        """
        SELECT
            b.*,
            u.name AS user_name,
            u.email AS user_email,
            e.title AS event_title,
            e.category AS event_category
        FROM bookings b
        JOIN users u ON b.user_id = u.id
        JOIN events e ON b.event_id = e.id
        ORDER BY b.id DESC
        """
    ).fetchall()

    # Summary numbers for admin dashboard cards.
    total_events = len(events)
    total_bookings = len(bookings)
    confirmed_bookings = sum(1 for b in bookings if b["booking_status"] == "Confirmed")
    total_revenue = sum(
        b["total_price"] for b in bookings if b["booking_status"] == "Confirmed"
    )
    total_users = sum(1 for u in users if u["role"] == "user")

    conn.close()

    return render_template(
        "admin.html",
        events=events,
        users=users,
        bookings=bookings,
        total_events=total_events,
        total_bookings=total_bookings,
        confirmed_bookings=confirmed_bookings,
        total_revenue=total_revenue,
        total_users=total_users,
    )


@app.route("/admin/cancel-booking/<int:booking_id>", methods=["POST"])
@admin_required
def admin_cancel_booking(booking_id):
    """Allow Admin to cancel any user's confirmed booking and return seats."""
    conn = get_db_connection()
    booking = conn.execute(
        "SELECT * FROM bookings WHERE id = ?", (booking_id,)
    ).fetchone()

    if not booking:
        conn.close()
        flash("Booking not found.", "danger")
        return redirect(url_for("admin_dashboard"))

    if booking["booking_status"] == "Cancelled":
        conn.close()
        flash("This booking is already cancelled.", "warning")
        return redirect(url_for("admin_dashboard"))

    conn.execute(
        "UPDATE bookings SET booking_status = 'Cancelled' WHERE id = ?",
        (booking_id,),
    )
    conn.execute(
        "UPDATE events SET available_seats = available_seats + ? WHERE id = ?",
        (booking["seats_booked"], booking["event_id"]),
    )
    conn.commit()
    conn.close()

    flash(
        f"Admin cancelled ticket {booking['ticket_id']}. {booking['seats_booked']} seat(s) returned.",
        "info",
    )
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/toggle-role/<int:user_id>", methods=["POST"])
@admin_required
def admin_toggle_role(user_id):
    """Promote a user to admin or demote an admin to normal user."""
    if user_id == session.get("user_id"):
        flash("You cannot change your own admin role while logged in.", "warning")
        return redirect(url_for("admin_dashboard"))

    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if not user:
        conn.close()
        flash("User not found.", "danger")
        return redirect(url_for("admin_dashboard"))

    new_role = "admin" if user["role"] == "user" else "user"
    conn.execute("UPDATE users SET role = ? WHERE id = ?", (new_role, user_id))
    conn.commit()
    conn.close()

    flash(f"Updated role for {user['name']} to '{new_role}'.", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/delete-user/<int:user_id>", methods=["POST"])
@admin_required
def admin_delete_user(user_id):
    """Delete a user account and return any confirmed seats they held."""
    if user_id == session.get("user_id"):
        flash("You cannot delete your own logged-in admin account.", "warning")
        return redirect(url_for("admin_dashboard"))

    conn = get_db_connection()
    user = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    if not user:
        conn.close()
        flash("User not found.", "danger")
        return redirect(url_for("admin_dashboard"))

    # Return seats from all confirmed bookings of this user before deleting.
    confirmed = conn.execute(
        "SELECT event_id, seats_booked FROM bookings WHERE user_id = ? AND booking_status = 'Confirmed'",
        (user_id,),
    ).fetchall()
    for row in confirmed:
        conn.execute(
            "UPDATE events SET available_seats = available_seats + ? WHERE id = ?",
            (row["seats_booked"], row["event_id"]),
        )

    conn.execute("DELETE FROM bookings WHERE user_id = ?", (user_id,))
    conn.execute("DELETE FROM users WHERE id = ?", (user_id,))
    conn.commit()
    conn.close()

    flash(f"User '{user['name']}' deleted and their active seats were restored.", "info")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/add-event", methods=["POST"])
@admin_required
def add_event():
    title = request.form.get("title", "").strip()
    category = request.form.get("category", "").strip()
    venue = request.form.get("venue", "").strip()
    event_date = request.form.get("event_date", "").strip()
    event_time = request.form.get("event_time", "").strip()
    price = request.form.get("price", type=float)
    total_seats = request.form.get("total_seats", type=int)
    description = request.form.get("description", "").strip()

    if not title or not category or not venue or not event_date or not event_time:
        flash("Please fill all required event details.", "danger")
        return redirect(url_for("admin_dashboard"))

    if price is None or price <= 0 or total_seats is None or total_seats <= 0:
        flash("Price and Total Seats must be positive numbers.", "danger")
        return redirect(url_for("admin_dashboard"))

    # Keep total seats within a neat visual range for the seat map.
    if total_seats > 80:
        total_seats = 80

    conn = get_db_connection()
    conn.execute(
        """
        INSERT INTO events
        (title, category, venue, event_date, event_time, price, total_seats, available_seats, description)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            title,
            category,
            venue,
            event_date,
            event_time,
            price,
            total_seats,
            total_seats,
            description,
        ),
    )
    conn.commit()
    conn.close()

    flash(f"Event '{title}' added successfully!", "success")
    return redirect(url_for("admin_dashboard"))


@app.route("/admin/delete-event/<int:event_id>", methods=["POST"])
@admin_required
def delete_event(event_id):
    conn = get_db_connection()
    event = conn.execute("SELECT title FROM events WHERE id = ?", (event_id,)).fetchone()

    if not event:
        conn.close()
        flash("Event not found.", "danger")
        return redirect(url_for("admin_dashboard"))

    # Delete bookings for this event first to respect foreign key constraint.
    conn.execute("DELETE FROM bookings WHERE event_id = ?", (event_id,))
    conn.execute("DELETE FROM events WHERE id = ?", (event_id,))
    conn.commit()
    conn.close()

    flash(f"Event '{event['title']}' deleted.", "info")
    return redirect(url_for("admin_dashboard"))


# ------------------------------------------------------------------------------
# 9. Run the Flask Application
# ------------------------------------------------------------------------------
# Always initialize the SQLite database when the app starts.
init_db()

if __name__ == "__main__":
    # Use PORT from environment (for Render/cloud hosting), default to 5000 locally.
    port = int(os.environ.get("PORT", 5000))
    debug_mode = os.environ.get("FLASK_DEBUG", "false").lower() == "true"
    app.run(host="0.0.0.0", port=port, debug=debug_mode)
