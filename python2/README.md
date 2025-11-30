# My Django Website

A basic Django website to get you started with web development in Python.

## Prerequisites

- Python 3.8 or higher
- pip (Python package installer)

## Setup Instructions

### 1. Install Django

First, install Django using pip:

```bash
pip install -r requirements.txt
```

Or install Django directly:

```bash
pip install Django
```

### 2. Run Database Migrations

Django uses a database to store information. Run the initial migrations:

```bash
python manage.py migrate
```

### 3. Create a Superuser (Optional)

If you want to access the Django admin panel, create a superuser:

```bash
python manage.py createsuperuser
```

Follow the prompts to create your admin account.

### 4. Start the Development Server

Run the development server:

```bash
python manage.py runserver
```

The server will start at `http://127.0.0.1:8000/`

Open your web browser and visit:
- Home page: http://127.0.0.1:8000/
- About page: http://127.0.0.1:8000/about/
- Admin panel: http://127.0.0.1:8000/admin/ (if you created a superuser)

## Project Structure

```
python2/
├── manage.py              # Django's command-line utility
├── requirements.txt       # Python dependencies
├── mywebsite/               # Main project directory
│   ├── __init__.py
│   ├── settings.py        # Project settings
│   ├── urls.py            # Main URL configuration
│   ├── wsgi.py            # WSGI configuration
│   └── asgi.py            # ASGI configuration
├── home/                  # Home app
│   ├── __init__.py
│   ├── apps.py
│   ├── views.py           # View functions
│   ├── urls.py            # App URL configuration
│   └── templates/         # HTML templates
│       └── home/
│           ├── index.html
│           └── about.html
└── README.md              # This file
```

## What's Next?

- Learn about Django models to add a database
- Create more pages and views
- Add user authentication
- Style your website with CSS frameworks like Bootstrap
- Deploy your website online

## Resources

- [Django Documentation](https://docs.djangoproject.com/)
- [Django Tutorial](https://docs.djangoproject.com/en/stable/intro/tutorial01/)

Happy coding! 🚀

