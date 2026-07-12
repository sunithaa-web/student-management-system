# Student Management System

A modern, full-featured **Student Management System** built with Python Flask, SQLAlchemy, Bootstrap 5, and SQLite.

---

## Features

- 🎓 **Dashboard** with real-time statistics and department breakdown
- 👨‍🎓 **Student CRUD** — Add, View, Edit, Delete students with photo upload
- 🔍 **Live Search** — Search by name, roll number, department, email, phone
- 📊 **Export CSV** — Download full student database
- 🌙 **Dark Mode** — Toggle dark/light theme
- 🔐 **Authentication** — Admin login with session management
- 📱 **Fully Responsive** — Works on mobile, tablet, desktop
- 🖨️ **Print Support** — Print student profiles
- ⌨️ **Keyboard Shortcuts** — `Alt+A` Add, `Alt+S` Students, `Alt+F` Search
- 📄 **Pagination** & **Sorting** on student list
- 🔔 **Toast Notifications** for all actions

---

## Tech Stack

| Layer      | Technology                   |
|------------|------------------------------|
| Backend    | Python 3, Flask, SQLAlchemy  |
| Frontend   | HTML5, CSS3, Bootstrap 5     |
| Database   | SQLite (default)             |
| Auth       | Flask-Login, Werkzeug        |
| Fonts      | Google Fonts (Poppins)       |
| Icons      | Bootstrap Icons              |

---

## Project Structure

```
student-management-system/
├── app.py                    # Main Flask application
├── models.py                 # SQLAlchemy models (Student, Admin)
├── requirements.txt          # Python dependencies
├── README.md                 # This file
│
├── static/
│   ├── css/style.css         # Main stylesheet (design system)
│   └── js/main.js            # JavaScript (dark mode, search, toasts…)
│
├── templates/
│   ├── base.html             # Base template (sidebar + topbar)
│   ├── login.html            # Standalone login page
│   ├── dashboard.html        # Dashboard with stats
│   ├── students.html         # Students list with pagination
│   ├── add_student.html      # Add new student form
│   ├── edit_student.html     # Edit student form
│   ├── student_details.html  # Student profile page
│   ├── search.html           # Search page
│   └── 404.html              # Error pages
│
└── database/
    └── students.db           # SQLite database (auto-created)
```

---

## Installation & Setup

### Prerequisites
- Python 3.8+
- pip

### Steps

```bash
# 1. Navigate to project directory
cd "student management system"

# 2. (Optional) Create virtual environment
python -m venv venv
venv\Scripts\activate       # Windows
# source venv/bin/activate  # Linux/Mac

# 3. Install dependencies
pip install -r requirements.txt

# 4. Run the application
python app.py
```

The app starts at **http://127.0.0.1:5000**

### Default Login Credentials
| Field    | Value      |
|----------|------------|
| Username | `admin`    |
| Password | `admin123` |

> ⚠️ Change the default password in production!

---

## Switching to MySQL

1. Install MySQL driver:
   ```bash
   pip install PyMySQL
   ```

2. Update `app.config` in `app.py`:
   ```python
   app.config['SQLALCHEMY_DATABASE_URI'] = (
       'mysql+pymysql://username:password@localhost/sms_db'
   )
   ```

3. Create the database in MySQL:
   ```sql
   CREATE DATABASE sms_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
   ```

---

## Keyboard Shortcuts

| Shortcut | Action          |
|----------|-----------------|
| `Alt+A`  | Add student     |
| `Alt+S`  | View students   |
| `Alt+F`  | Focus search    |
| `Esc`    | Close modals    |

---

## License

MIT — free to use and modify.
