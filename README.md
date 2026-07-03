# Student Performance Analysis System

A full-featured web application built with **Django 4.2**, **HTML5**, **CSS3**, and **JavaScript (Chart.js)** for analyzing and tracking student academic performance.

---

## Features

- **Dashboard** — real-time stats, charts, top students, pass/fail overview
- **Student Management** — add, edit, delete, search, filter students
- **Subject Management** — add and manage subjects per class
- **Exam Results** — record marks for any exam type; grade auto-calculated
- **Data Analysis** — subject-wise averages, class comparisons, grade distributions, exam trends
- **Class Rankings** — rank students within/across classes
- **CSV/Excel Upload** — bulk import students, subjects, results
- **Interactive Charts** — powered by Chart.js (bar, line, doughnut, horizontal bar)
- **Admin Panel** — full Django admin at `/admin/`
- **Authentication** — login required for all pages

---

## Quick Start (Local)

### 1. Requirements
- Python 3.10 or later
- pip

### 2. Set Up Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac / Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Apply Database Migrations

```bash
python manage.py migrate
```

### 5. Seed Sample Data (Recommended for first run)

```bash
python manage.py seed_data
```

This creates:
- Admin user: `admin` / `admin123`
- 80 sample students across 4 classes
- 9 subjects
- ~2000 exam results with realistic grade distributions

### 6. Run the Development Server

```bash
python manage.py runserver
```

Open your browser at: **http://127.0.0.1:8000**

Login with: `admin` / `admin123`

---

## CSV Upload Format

### Students CSV
```
student_id,first_name,last_name,email,gender,class_name,section,roll_number
STU001,Alice,Johnson,alice@school.edu,Female,10A,A,1
```

### Subjects CSV
```
code,name,class_name,max_marks,teacher
MATH10,Mathematics,10A,100,Mr. Sharma
```

### Results CSV
```
student_id,subject_code,exam_type,exam_date,marks_obtained,max_marks
STU001,MATH10,Final,2024-03-15,85,100
```
**Exam types:** Unit Test 1, Unit Test 2, Mid Term, Pre Final, Final, Assignment, Quiz

Sample CSV files are in the `sample_data/` folder.

---

## Grading Scale

| Grade | Range  |
|-------|--------|
| A+    | 95–100 |
| A     | 90–94  |
| A-    | 85–89  |
| B+    | 80–84  |
| B     | 75–79  |
| B-    | 70–74  |
| C+    | 65–69  |
| C     | 60–64  |
| C-    | 55–59  |
| D     | 50–54  |
| F     | 0–49   |

---

## How to Go Live (Deploy to Production)

### Option 1: Deploy on Railway (Easiest — Free tier available)

1. Go to [railway.app](https://railway.app) and sign up
2. Click **New Project → Deploy from GitHub Repo**
3. Push your project to GitHub first:
   ```bash
   git init
   git add .
   git commit -m "Initial commit"
   git remote add origin https://github.com/YOUR_USERNAME/YOUR_REPO.git
   git push -u origin main
   ```
4. On Railway: select your repo, Railway auto-detects Django
5. Add environment variables in Railway dashboard:
   - `SECRET_KEY` = any long random string (e.g. `openssl rand -hex 32`)
   - `DEBUG` = `False`
   - `ALLOWED_HOSTS` = your-app.railway.app
6. Railway gives you a public URL — your app is live!
7. Run migrations on Railway:
   ```bash
   railway run python manage.py migrate
   railway run python manage.py seed_data
   ```

---

### Option 2: Deploy on Render (Free tier available)

1. Sign up at [render.com](https://render.com)
2. Push code to GitHub
3. New → Web Service → connect your GitHub repo
4. Settings:
   - **Build Command:** `pip install -r requirements.txt && python manage.py collectstatic --noinput`
   - **Start Command:** `gunicorn student_performance.wsgi:application`
5. Add environment variables:
   - `SECRET_KEY` = random string
   - `DEBUG` = `False`
   - `ALLOWED_HOSTS` = your-app.onrender.com
6. Click Deploy — you get a free public URL

---

### Option 3: Deploy on PythonAnywhere (Beginner friendly)

1. Sign up at [pythonanywhere.com](https://www.pythonanywhere.com)
2. Upload the project ZIP via the Files tab
3. In a Bash console:
   ```bash
   unzip student_performance_system.zip
   cd student_performance_project
   mkvirtualenv --python=/usr/bin/python3.10 myenv
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py seed_data
   python manage.py collectstatic
   ```
4. Go to **Web** tab → Add a new web app → Manual config → Python 3.10
5. Set the WSGI file path to `student_performance/wsgi.py`
6. Set virtualenv path
7. Click **Reload** — your app is live at `yourusername.pythonanywhere.com`

---

### Option 4: Deploy on a VPS (DigitalOcean / AWS / Azure)

1. SSH into your server
2. Install Python, Nginx, Gunicorn:
   ```bash
   sudo apt update && sudo apt install python3-pip python3-venv nginx -y
   ```
3. Upload project files and set up virtualenv:
   ```bash
   python3 -m venv venv && source venv/bin/activate
   pip install -r requirements.txt
   python manage.py migrate && python manage.py collectstatic
   ```
4. Create a Gunicorn service (`/etc/systemd/system/gunicorn.service`)
5. Configure Nginx to proxy to Gunicorn
6. Point your domain DNS to the server IP

---

## Production Checklist

Before going live, update `student_performance/settings.py`:

```python
DEBUG = False
SECRET_KEY = 'your-long-random-secret-key-here'
ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']

# For production database (optional — PostgreSQL recommended)
DATABASES = {
    'default': {
        'ENGINE': 'django.db.backends.postgresql',
        'NAME': 'your_db_name',
        'USER': 'your_db_user',
        'PASSWORD': 'your_password',
        'HOST': 'localhost',
        'PORT': '5432',
    }
}
```

---

## Project Structure

```
student_performance_project/
├── manage.py
├── requirements.txt
├── README.md
├── db.sqlite3              ← created after migrate
├── sample_data/            ← CSV templates for bulk import
│   ├── students_sample.csv
│   ├── subjects_sample.csv
│   └── results_sample.csv
├── static/
│   ├── css/style.css       ← all custom CSS
│   └── js/
│       ├── main.js         ← sidebar, alerts
│       └── charts.js       ← Chart.js configuration
├── student_performance/    ← Django project config
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── students/               ← main app
    ├── models.py           ← Student, Subject, ExamResult, Attendance
    ├── views.py            ← all views + JSON API endpoints
    ├── urls.py
    ├── forms.py
    ├── admin.py
    ├── management/commands/seed_data.py
    └── templates/students/ ← all HTML templates
```

---

## Tech Stack

| Layer     | Technology                         |
|-----------|------------------------------------|
| Backend   | Django 4.2, Python 3.10+           |
| Database  | SQLite (dev) / PostgreSQL (prod)   |
| Frontend  | HTML5, CSS3, Bootstrap 5.3         |
| Charts    | Chart.js 4.4                       |
| Icons     | Bootstrap Icons 1.11               |
| Fonts     | Google Fonts (Inter)               |
| Forms     | django-crispy-forms + Bootstrap 5  |
| Deploy    | Gunicorn + WhiteNoise              |
