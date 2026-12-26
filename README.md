# Runbhoomi Ticket Booking System

A simple, full-stack **Ticket Booking System** built for **Final Year College Submission** using **HTML, CSS, JavaScript, Python Flask, and SQLite**.

Users can browse and book tickets for **Movies, Trains, Buses, and College Events**, pick seats visually, complete a simulated **Card / UPI payment**, receive an instant **`RB-XXXX` Ticket ID**, download their ticket, or cancel it (automatically returning seats to the database). Admins can add/delete events and view all bookings.

---

## Tech Stack

- **Frontend:** HTML5, CSS3, Vanilla JavaScript
- **Backend:** Python 3, Flask
- **Database:** SQLite (`database.db`)
- **Security:** Password hashing using `werkzeug.security` and session-based authentication

---

## Folder Structure

```text
Runbhoomi/
├── app.py                 # Flask backend with all routes & SQLite setup
├── database.db            # SQLite database (auto-created when app.py runs)
├── requirements.txt       # Python dependencies (Flask)
├── README.md              # Project documentation
├── templates/
│   ├── index.html         # Home page (events list, search, category filter)
│   ├── login.html         # Login page (User & Admin)
│   ├── register.html      # New user registration page
│   ├── booking.html       # Seat selection + fake Card/UPI payment simulation
│   ├── my_tickets.html    # User's booked tickets, download & cancel options
│   └── admin.html         # Admin dashboard (add/delete events, view bookings)
└── static/
    ├── style.css          # Responsive styling
    └── script.js          # Seat picker, price calculator & payment simulation
```

---

## Full Features

1. **User Module:** Register, Login, and Logout with hashed passwords saved in SQLite.
2. **Admin Module:** Dedicated **Admin Login** (`/admin/login`), Dashboard stats, Add Event, Delete Event, **View/Download/Cancel Any User's Booking** (auto-returns seats), and **Manage All Users** (promote/demote role, delete user & restore active seats).
3. **Home Page:** Displays all events from SQLite (`Movie`, `Train`, `Bus`, `College Event`) with price, date, time, venue, and live available seat count.
4. **Booking Module:** Select Event → Choose Seats on interactive seat grid → Live total price calculation → Instant unique Ticket ID generation (`RB-XXXX`).
5. **Payment Simulation:** Fake payment step supporting **UPI** and **Credit/Debit Card** options with validation and processing animation before confirming the booking.
6. **My Tickets Page:** Shows only the logged-in user's bookings, with **Download Ticket** (`.txt` e-ticket) and **Cancel Ticket** (returns cancelled seats back to the `events` table).
7. **Search & Filter:** Search by event name/venue and filter by category (`All`, `Movie`, `Train`, `Bus`, `College Event`).

---

## Demo Login Credentials

When you run `app.py` for the first time, the database is created automatically with sample events and two demo accounts:

| Role | Email | Password |
| :--- | :--- | :--- |
| **Admin** | `maheshbellale02@gmail.com` | Set via `ADMIN_PASSWORD` env var (local default: `admin123`) |
| **Student User** | `student@runbhoomi.com` | `student123` |

---

## How to Install

1. Make sure **Python 3.10+** is installed on your computer:
   ```bash
   python --version
   ```
2. Open a terminal inside this project folder (`d:\College Project`).
3. *(Optional)* Create and activate a virtual environment:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   ```
4. Install the required package from `requirements.txt`:
   ```bash
   pip install -r requirements.txt
   ```

---

## How to Run

1. Start the Flask server:
   ```bash
   python app.py
   ```
2. Open your browser and go to:
   ```text
   http://127.0.0.1:5000
   ```
3. You can browse events immediately, register a new user, or login using the demo credentials above.

---

## ER Diagram & Explanation

```mermaid
erDiagram
    USERS ||--o{ BOOKINGS : "places"
    EVENTS ||--o{ BOOKINGS : "has"

    USERS {
        int id PK
        string name
        string email UK
        string password
        string role
        string created_at
    }

    EVENTS {
        int id PK
        string title
        string category
        string venue
        string event_date
        string event_time
        float price
        int total_seats
        int available_seats
        string description
    }

    BOOKINGS {
        int id PK
        string ticket_id UK
        int user_id FK
        int event_id FK
        int seats_booked
        string seat_numbers
        float total_price
        string payment_method
        string payment_status
        string booking_status
        string booked_at
    }
```

### Simple Explanation for Viva

- **`USERS` Table:** Stores both normal users (`role = 'user'`) and admins (`role = 'admin'`). Each user has a unique `email`, and the password is stored securely as a hash.
- **`EVENTS` Table:** Stores all Movies, Trains, Buses, and College Events. It tracks both `total_seats` and `available_seats` so seat availability stays accurate after every booking or cancellation.
- **`BOOKINGS` Table:** Connects `USERS` and `EVENTS` using foreign keys (`user_id` and `event_id`). Every booking gets a unique `ticket_id` (`RB-XXXX`), exact `seat_numbers` (e.g., `A1, A2`), `total_price`, `payment_method`, and `booking_status` (`Confirmed` or `Cancelled`).
- **Relationships:**
  - **One-to-Many (`USERS` → `BOOKINGS`):** One user can book many tickets.
  - **One-to-Many (`EVENTS` → `BOOKINGS`):** One event can have many bookings from different users.

---

## Quick Viva Notes (How Everything Works)

- **How does seat return work on cancellation?**  
  When a user clicks *Cancel Ticket*, the `/cancel-ticket/<id>` route updates `booking_status` to `'Cancelled'` and runs `UPDATE events SET available_seats = available_seats + seats_booked`.
- **How are double bookings prevented?**  
  The `/booking/<event_id>` route fetches all `Confirmed` seat numbers and disables them in the UI. The `/book` route checks those seat numbers again on the server before saving.
- **How is the Ticket ID generated?**  
  `generate_ticket_id()` in `app.py` generates `RB-XXXX` with 4 random digits and checks SQLite to guarantee uniqueness.
- **Why SQLite?**  
  It is lightweight, requires zero separate database server installation, and stores everything neatly in `database.db`.

---

## Future Scope

- Integrate a real payment gateway such as **Razorpay** or **Stripe** (sandbox/live).
- Send **Email / SMS ticket confirmations** with a **QR Code** for venue check-in.
- Generate downloadable **PDF tickets** with barcode/QR scanning.
- Add **forgot password / OTP verification** and user profile editing.
- Add **seat categories** (Silver, Gold, Platinum) with different pricing tiers.
- Deploy online using **Render**, **Railway**, or **PythonAnywhere**.
