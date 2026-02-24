# SootheU Backend

## Project Purpose
SootheU aims to deliver a smart, accessible mental-health platform that blends AI-driven emotional support with professional therapy services. It provides users with an avatar-based chatbot for real-time mood regulation, sentiment analysis, and personalized CBT-inspired guidance. Alongside this, the system connects users to certified therapists through secure scheduling and payment workflows. The goal is to close the gap between self-help tools and formal mental-health care through a scalable, digital-first experience.


## Tech Stack

- Python 3.13
- Django 5.x
- Django REST Framework
- PostgreSQL
- Pipenv (dependency management)
- django-environ (environment configuration)

---

## Project Structure

```
sootheU-backend/
│
├── config/ # Project configuration
│ ├── settings.py
│ ├── urls.py
│ ├── asgi.py
│ └── wsgi.py
│
├── features/ # Domain-based apps
│ ├── users/
│ │   ├── __init__.py
│ │   ├── admin.py
│ │   ├── apps.py
│ │   ├── models.py
│ │   ├── serializers.py            
│ │   ├── services.py               # business logic (service layer)
│ │   ├── validators.py
│ │   ├── views.py
│ │   ├── urls.py
│ │   └── tests.py
│ └── appointments/
│
├── .env # Environment variables (not committed)
├── .env.example # Environment template
├── .gitignore
├── README.md
├── manage.py
├── Pipfile
└── Pipfile.lock
```

Architecture follows **feature-based modular structure**.

---

# Setup Guide (Windows)

## Clone Repository

```
git clone https://github.com/SootheU-FYP/SootheU-backend.git
cd sootheU-backend
```
## Install Dependencies
```
pipenv install
```
If you want strict installation from lock file:
```
pipenv install --deploy --ignore-pipfile
```
## Activate Virtual Environment
```
pipenv shell
```
## Create .env File
Copy template:
```
copy .env.example .env
```
Update values:
```
DEBUG=True
SECRET_KEY=your-secret-key
DATABASE_URL=postgres://postgres:password@localhost:5432/sootheu_db
```
## Make Migrations
```
python manage.py makemigrations
```
## Run Migrations
```
python manage.py migrate
```
## Create Superuser
```
python manage.py createsuperuser
```
Used to access:
http://127.0.0.1:8000/admin/
## Run Development Server
```
python manage.py runserver
```
# Development Workflow
Create new app inside features:
```
python manage.py startapp payments features/payments
```
Register app as **"features.payments"** inside INSTALLED_APPS and change its name as **"features.payments"** inside apps.py of payments folder.
