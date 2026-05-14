# Calorie Counter

A Django-based web application for tracking daily calorie intake. Users can add food items with their calorie counts, log meals, view daily totals, and reset the day's entries.

## Features

- **Food Database** — Add, edit, search, and delete food items with calorie info
- **Meal Logging** — Log meals with food, amount, and meal type (breakfast/lunch/dinner/snack)
- **Daily Dashboard** — View today's entries grouped by meal with macro totals
- **Weekly Chart** — Quick bar chart showing calorie totals for the last 7 days
- **Reset** — Clear all of today's entries with one click

## Tech Stack

- Python 3.x + Django 3.x
- PostgreSQL
- Tailwind CSS (CDN)
- Git

## Local Setup

### Prerequisites

- Python 3.10+
- PostgreSQL 14+

### Installation

```bash
# Clone the repo
git clone <repo-url>
cd calorie_counter

# Create and activate virtual environment
python -m venv venv
source venv/bin/activate  # Linux/macOS
# venv\Scripts\activate   # Windows

# Install dependencies
pip install -r requirements.txt

# Create the PostgreSQL database
createdb calorie_app

# Configure environment variables (optional -- defaults below)
export DB_NAME=calorie_app
export DB_USER=levi
export DB_PASSWORD=your_password
export DB_HOST=localhost
export DB_PORT=5432
export DJANGO_SECRET_KEY=your-secret-key
export DJANGO_DEBUG=True

# Run migrations
python manage.py migrate

# Create a superuser (for admin access)
python manage.py createsuperuser

# Start the dev server
python manage.py runserver
```

Visit **http://127.0.0.1:8000** in your browser.

## Project Structure

```
calorie_counter/
├── config/               # Django project settings
│   ├── __init__.py
│   ├── asgi.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
├── tracker/              # Calorie tracking app
│   ├── migrations/
│   ├── templates/tracker/
│   │   ├── _entry.html
│   │   ├── dashboard.html
│   │   ├── food_form.html
│   │   ├── food_list.html
│   │   └── log_meal.html
│   ├── __init__.py
│   ├── admin.py
│   ├── apps.py
│   ├── models.py
│   ├── tests.py
│   ├── urls.py
│   └── views.py
├── templates/
│   └── base.html
├── manage.py
├── requirements.txt
└── README.md
```

## Deployment (Render)

1. Push the repo to GitHub
2. On Render, create a **Web Service** connected to your repo
3. Set the **Build Command**:
   ```bash
   pip install -r requirements.txt && python manage.py migrate && python manage.py collectstatic --noinput
   ```
4. Set the **Start Command**:
   ```bash
   gunicorn config.wsgi:application
   ```
5. Add environment variables in Render dashboard:
   - `DJANGO_SECRET_KEY`
   - `DJANGO_DEBUG` = `False`
   - `DJANGO_ALLOWED_HOSTS` = your Render domain
   - `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` (Render PostgreSQL)

## Security

- Secret key is loaded from environment variable; falls back to a dev-only default
- CSRF protection enabled
- Database credentials loaded from environment variables
- Debug mode disabled in production
- All user input validated through Django forms/validators
