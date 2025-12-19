# EduTech Learning Platform

A comprehensive Django-based Learning Management System (LMS) for Computer Networking and Hardware Maintenance professional certifications.

![Django](https://img.shields.io/badge/Django-4.2.7-green.svg)
![Python](https://img.shields.io/badge/Python-3.11-blue.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## 🎓 Overview

EduTech is a full-featured learning platform that connects expert tutors with learners seeking professional certifications in IT fields. The platform supports comprehensive course management, progress tracking, assessments, and automated certificate generation.

## ✨ Features

### For Learners
- 📚 Browse and enroll in professional certifications
- 📊 Track learning progress in real-time
- 📝 Complete interactive modules (video, text, images)
- ✅ Take MCQ assessments with pass/fail tracking
- 🏆 Earn and download professional certificates
- 🎨 Light/Dark theme toggle
- 📱 Fully responsive design

### For Tutors
- 🎯 Create comprehensive certification programs
- 📖 Add multiple courses per certification
- 🧩 Create diverse module types (video, text, image, assessment)
- ❓ Design MCQ assessments with multiple attempts
- 👥 Track student enrollments and completions
- ✏️ Rich text editor for content creation
- 📈 View student statistics

### For Administrators
- ✅ Approve/reject tutor applications
- 👀 Manage all platform content
- 📊 View platform statistics
- 🔧 Configure system settings

## 🛠️ Technology Stack

- **Backend:** Django 4.2.7
- **Database:** PostgreSQL / SQLite
- **Frontend:** Bootstrap 5, jQuery
- **PDF Generation:** ReportLab
- **Security:** Bleach (XSS protection)
- **Deployment:** Gunicorn, WhiteNoise

## 📋 Prerequisites

- Python 3.11+
- PostgreSQL (optional, SQLite works for development)
- pip and virtualenv

## 🚀 Local Installation

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd edutech_platform
```

### 2. Create virtual environment
```bash
python -m venv venv

# On Windows
venv\Scripts\activate

# On Mac/Linux
source venv/bin/activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Configure environment variables
Create a `.env` file in the root directory:

```env
SECRET_KEY=your-super-secret-key-here-change-in-production
DEBUG=True

# Database (PostgreSQL)
DB_NAME=edutech_db
DB_USER=postgres
DB_PASSWORD=your_password
DB_HOST=localhost
DB_PORT=5432

# Email Configuration
EMAIL_HOST=smtp.gmail.com
EMAIL_PORT=587
EMAIL_USE_TLS=True
EMAIL_HOST_USER=your_email@gmail.com
EMAIL_HOST_PASSWORD=your_app_password
DEFAULT_FROM_EMAIL=noreply@edutech.com
```

**Note:** For SQLite (simpler for development), you don't need the DB_ variables.

### 5. Create database (PostgreSQL only)
```bash
# On Mac/Linux
createdb edutech_db

# On Windows with PostgreSQL
psql -U postgres
CREATE DATABASE edutech_db;
\q
```

**For SQLite:** Skip this step - Django will create the database automatically.

### 6. Run migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 7. Create superuser
```bash
python manage.py createsuperuser
```

Follow the prompts to create an admin account.

### 8. Create media directories
```bash
mkdir -p media/profiles media/certifications media/modules/images media/certificates
```

### 9. Run the development server
```bash
python manage.py runserver
```

Visit `http://localhost:8000` to see the application.

## 📱 Usage Guide

### First-Time Setup

1. **Access Admin Panel:** Navigate to `http://localhost:8000/admin/` and login with your superuser credentials.

2. **Register a Tutor:**
   - Go to `http://localhost:8000/accounts/register/tutor/`
   - Fill in all required fields
   - Go back to admin panel and approve the tutor account

3. **Create Content as Tutor:**
   - Login as tutor
   - Create a professional certification
   - Add courses to the certification
   - Add modules (video URLs, text, images, assessments)
   - For assessments: Add MCQ questions

4. **Register as Learner:**
   - Go to `http://localhost:8000/accounts/register/learner/`
   - Complete registration
   - Browse certifications and enroll

5. **Complete Learning Journey:**
   - View enrolled certification
   - Complete modules by marking them done
   - Take assessments (need 80% to pass)
   - Receive certificate automatically via email

## 🎨 Color Scheme

The platform uses a cohesive color palette:
- Primary: `#EAFFDA` (Light Green)
- Secondary: `#C7C7A6` (Sage)
- Accent: `#A49966` (Gold)
- Dark: `#605C4E` (Brown)
- Darkest: `#363020` (Dark Brown)

## 📁 Project Structure

```
edutech_platform/
├── accounts/              # User management app
│   ├── models.py         # User, LearnerProfile, TutorProfile
│   ├── views.py          # Authentication views
│   ├── forms.py          # Registration/login forms
│   └── templates/        # Account templates
├── courses/              # Course management app
│   ├── models.py         # Certification, Course, Module, etc.
│   ├── views.py          # Course CRUD views
│   ├── forms.py          # Course forms
│   ├── utils.py          # Certificate generation
│   └── templates/        # Course templates
├── edutech_platform/     # Project settings
│   ├── settings.py       # Django settings
│   └── urls.py           # Main URL configuration
├── media/                # User uploads
├── static/               # Static files (CSS, JS)
├── templates/            # Base templates
│   ├── base.html        # Base template
│   └── landing.html     # Landing page
├── manage.py             # Django management script
└── requirements.txt      # Python dependencies
```

## 🔒 Security Features

- CSRF protection on all forms
- XSS protection with bleach HTML sanitization
- SQL injection protection via Django ORM
- Password validation and hashing
- Secure file uploads with validation
- Role-based access control with decorators
- Session security
- HTTPS enforcement in production

## 🧪 Testing

### Manual Testing Workflow

1. **Admin Flow:**
   - Login to admin panel
   - Approve pending tutors
   - Verify user management

2. **Tutor Flow:**
   - Create certification with courses
   - Add various module types
   - Create assessment with questions
   - Verify content appears correctly

3. **Learner Flow:**
   - Enroll in certification
   - Complete non-assessment modules
   - Take assessment (try failing, then passing)
   - Verify certificate generation

### Run Tests (if implemented)
```bash
python manage.py test
```

## 🚀 Deployment to Render

### Prerequisites
- GitHub account
- Render account (free tier available)

### Step 1: Prepare for Production

1. **Update settings.py** - Add production settings at the end:

```python
import dj_database_url

# Production settings
if not DEBUG:
    SECURE_SSL_REDIRECT = True
    SESSION_COOKIE_SECURE = True
    CSRF_COOKIE_SECURE = True
    
    DATABASES['default'] = dj_database_url.config(
        default=config('DATABASE_URL', default=''),
        conn_max_age=600
    )
    
    MIDDLEWARE.insert(1, 'whitenoise.middleware.WhiteNoiseMiddleware')
    STATICFILES_STORAGE = 'whitenoise.storage.CompressedManifestStaticFilesStorage'
    
    ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='').split(',')
```

2. **Create build.sh** in root directory:

```bash
#!/usr/bin/env bash
set -o errexit

pip install -r requirements.txt
python manage.py collectstatic --no-input
python manage.py migrate
```

Make it executable:
```bash
chmod +x build.sh
```

3. **Create runtime.txt**:
```
python-3.11.6
```

### Step 2: Push to GitHub

```bash
git init
git add .
git commit -m "Initial commit"
git branch -M main
git remote add origin <your-github-repo-url>
git push -u origin main
```

### Step 3: Deploy on Render

1. **Go to Render Dashboard:** https://dashboard.render.com/

2. **Create New Web Service:**
   - Click "New +" → "Web Service"
   - Connect your GitHub repository
   - Configure:
     - **Name:** edutech-platform
     - **Environment:** Python 3
     - **Build Command:** `./build.sh`
     - **Start Command:** `gunicorn edutech_platform.wsgi:application`

3. **Add Environment Variables:**
   - `SECRET_KEY`: Generate a new secret key
   - `DEBUG`: False
   - `ALLOWED_HOSTS`: your-app.onrender.com
   - `DATABASE_URL`: (Render will provide this if you add PostgreSQL)
   - `EMAIL_HOST`: smtp.gmail.com
   - `EMAIL_PORT`: 587
   - `EMAIL_USE_TLS`: True
   - `EMAIL_HOST_USER`: your_email@gmail.com
   - `EMAIL_HOST_PASSWORD`: your_app_password

4. **Add PostgreSQL Database (Optional but Recommended):**
   - In Render dashboard, create "New PostgreSQL"
   - Name it and create
   - Copy the "Internal Database URL"
   - Add as `DATABASE_URL` environment variable in your web service

5. **Deploy:**
   - Click "Create Web Service"
   - Wait for build to complete (5-10 minutes)
   - Visit your app at `https://your-app.onrender.com`

6. **Create Superuser on Production:**
   - Go to Shell tab in Render dashboard
   - Run: `python manage.py createsuperuser`

## 💾 SQLite vs PostgreSQL for Production

### SQLite for Production (Your Question #4)

**Short Answer:** SQLite will work but is **NOT recommended** for production.

**Why SQLite is NOT ideal for production:**
- ❌ No concurrent write operations (locks database)
- ❌ Limited scalability (performance degrades with users)
- ❌ No built-in user management
- ❌ File-based (can be corrupted if server crashes)
- ❌ Render's filesystem is ephemeral (data can be lost)

**When SQLite is acceptable:**
- ✅ School projects / demos
- ✅ Very low traffic (< 10 concurrent users)
- ✅ Read-heavy applications
- ✅ Personal projects

### PostgreSQL for Production (Recommended)

**Why PostgreSQL is better:**
- ✅ Handles concurrent users efficiently
- ✅ Robust and reliable
- ✅ Better performance with many users
- ✅ Data persistence guaranteed
- ✅ Free tier on Render (500MB storage)

**Render PostgreSQL Setup:**
1. Create PostgreSQL database on Render (free tier)
2. Copy "Internal Database URL"
3. Add as `DATABASE_URL` environment variable
4. That's it! Django will use it automatically

**My Recommendation:** Use PostgreSQL on Render - it's free and takes 2 minutes to set up!

## 🔧 Environment Variables

| Variable | Description | Required | Example |
|----------|-------------|----------|---------|
| SECRET_KEY | Django secret key | Yes | `django-insecure-xyz123` |
| DEBUG | Debug mode | Yes | `False` (production) |
| DATABASE_URL | Database connection | No* | `postgres://user:pass@host/db` |
| ALLOWED_HOSTS | Allowed hostnames | Yes | `yourdomain.com,www.yourdomain.com` |
| EMAIL_HOST | SMTP server | No | `smtp.gmail.com` |
| EMAIL_PORT | SMTP port | No | `587` |
| EMAIL_USE_TLS | Use TLS | No | `True` |
| EMAIL_HOST_USER | Email address | No | `your@email.com` |
| EMAIL_HOST_PASSWORD | Email password | No | `your_app_password` |

*If not provided, SQLite will be used (not recommended for production)

## 📊 Database Schema

### Key Models

**User (Extended):**
- username, email, password
- user_type (learner/tutor)
- profile fields (city, state, date_of_birth, etc.)

**LearnerProfile:**
- reason_for_learning
- current_education_level
- learning_goals

**TutorProfile:**
- employment_status
- years_of_experience
- specialization
- is_approved (by admin)

**ProfessionalCertification:**
- title, description
- tutor (ForeignKey)
- difficulty_level
- duration_weeks

**Course:**
- certification (ForeignKey)
- title, description
- order

**Module:**
- course (ForeignKey)
- module_type (video/text/image/assessment)
- content fields
- is_assessment

**Question & Choice:**
- Assessment questions
- Multiple choice answers

**Enrollment:**
- learner, certification
- progress tracking
- completion status

**Certificate:**
- Generated PDF certificate
- Unique certificate number

## 🤝 Contributing

This is a school project. For group members:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit changes (`git commit -m 'Add AmazingFeature'`)
4. Push to branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 👥 Team

- **Developer:** [Your Name]
- **Project:** School Group Project
- **Course:** [Your Course Name]
- **Year:** 2024

## 🙏 Acknowledgments

- Django Documentation
- Bootstrap Team
- Font Awesome
- ReportLab Team
- Our course instructor

## 📧 Support

For issues or questions:
- Create an issue on GitHub
- Contact: your.email@example.com

## 🗺️ Roadmap

Future enhancements:
- [ ] Video progress tracking
- [ ] Discussion forums
- [ ] Live chat support
- [ ] Mobile app
- [ ] Payment integration
- [ ] Advanced analytics
- [ ] Email notifications for deadlines
- [ ] Peer review system

## 📸 Screenshots

### Landing Page
![Landing Page](screenshots/landing.png)

### Learner Dashboard
![Dashboard](screenshots/dashboard.png)

### Course Module
![Module](screenshots/module.png)

### Certificate
![Certificate](screenshots/certificate.png)

---

**Built with ❤️ for learners and educators**