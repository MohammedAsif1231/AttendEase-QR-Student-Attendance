# AttendEase – QR-Based Student Attendance System

AttendEase is a web-based student attendance management system that uses QR codes to make classroom attendance faster, easier, and more efficient.

Teachers can generate time-limited QR codes, and students can scan them to mark their attendance.

## Features

### Student
- Student registration and login
- Scan QR codes to mark attendance
- View attendance history
- View total classes, present, absent, and attendance percentage
- Duplicate attendance prevention

### Teacher
- Teacher registration and login
- Generate QR codes for classes
- Set QR code validity from 1 to 10 minutes
- View student attendance records

## Technology Stack

**Frontend**
- HTML5
- CSS3
- JavaScript

**Backend**
- Python
- Django

**Database**
- MySQL

**Other Tools**
- QRCode.js
- HTML5 QR Code Scanner
- Git and GitHub

## Project Structure

```text
QR_Student_Attendance/
│
├── backend/
│   ├── accounts/
│   ├── attendance/
│   ├── config/
│   └── manage.py
│
├── frontend/
│   ├── accounts/
│   ├── css/
│   ├── images/
│   ├── js/
│   ├── student/
│   ├── teacher/
│   └── index.html
│
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd QR_Student_Attendance
```

### 2. Create and activate virtual environment

```bash
cd backend
python -m venv .venv
```

Windows:

```powershell
.venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install -r ../requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root using `.env.example` as a template.

Add your own Django secret key and MySQL database credentials.

### 5. Create MySQL database

Create a database named:

```sql
CREATE DATABASE qr_attendance_db;
```

### 6. Run migrations

```bash
python manage.py migrate
```

### 7. Start Django backend

```bash
python manage.py runserver
```

Backend URL:

```text
http://127.0.0.1:8000/
```

### 8. Run frontend

Open `frontend/index.html` using VS Code Live Server.

Frontend URL:

```text
http://127.0.0.1:5500/
```

## Security

- Environment variables are used for sensitive configuration.
- Actual `.env` files and local database files should not be committed.
- QR codes have configurable expiration times.
- Duplicate attendance submissions are prevented.

## Future Improvements

- Cloud deployment
- Improved security and authentication
- Attendance reports and analytics
- Responsive UI enhancements

## Author

**Mohammed Asif**

GitHub: [MohammedAsif1231](https://github.com/MohammedAsif1231)

---

If you find this project useful, feel free to explore the repository.
