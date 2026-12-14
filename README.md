# Campus Meet Mini — Student Connect

Campus Meet Mini is a student networking web application built as a practical developer entrance assignment.

It allows registered students to manage their profiles, discover other students, and share text posts. Administrators have a separate dashboard for viewing and suspending student accounts.

## Features

### Student accounts
- Student registration and login
- Secure authentication through Supabase Auth
- Logout and session management
- Suspended-account access restrictions

### Student profiles
- Full name
- Matriculation number
- Department
- Profile editing

### Student directory
- View active registered students
- Search students by name
- Filter students by department
- Hide administrator accounts from the directory

### Student posts
- Create text posts
- View posts
- Delete your own posts
- Server-side content validation

### Administration
- Separate admin dashboard
- View registered students
- Search student records
- Suspend student accounts
- Role-based access restrictions

## Technologies

- HTML
- CSS
- JavaScript
- Python
- Flask
- Supabase Authentication
- Supabase PostgreSQL
- Git and GitHub

## Project Structure

```text
CampusMeetMini/
├── app.py
├── config.py
├── backend/
│   ├── auth.py
│   ├── students.py
│   ├── posts.py
│   ├── admin.py
│   ├── admin_routes.py
│   ├── access.py
│   └── supabase_client.py
├── database/
│   ├── schema.sql
│   └── security_migration.sql
├── scripts/
├── static/
│   ├── css/
│   └── js/
├── templates/
│   ├── index.html
│   └── admin.html
├── requirements.txt
├── .env.example
└── README.md
```

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd CampusMeetMini
```

### 2. Create a virtual environment

```bash
python -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file using `.env.example` as a guide.

Required variables:

```env
SUPABASE_URL=
SUPABASE_PUBLISHABLE_KEY=
SUPABASE_SECRET_KEY=
FLASK_SECRET_KEY=
```

Never commit your actual `.env` file or secret keys to GitHub.

### 5. Configure the database

Open the Supabase SQL Editor and execute:

1. `database/schema.sql`
2. `database/security_migration.sql`

Use a dedicated Supabase project and dummy student accounts for assessment.

### 6. Run the application

```bash
python app.py
```

Open the local address displayed by Flask in your browser.

## Security

- Supabase Auth handles password storage and authentication.
- Flask manages application sessions.
- Backend routes enforce authentication and role checks.
- PostgreSQL Row Level Security protects student records and posts.
- Students can update only permitted profile fields.
- Students can delete only their own posts.
- Administrative operations require administrator authorization.
- Secret keys are stored in environment variables.

## Testing

The application was developed and tested using dummy student and administrator accounts.

Tested functionality includes authentication, profile editing, directory search, department filtering, post creation and deletion, administrator access, and account suspension.

## Important Notes

- This project is an educational assessment application.
- Use dummy student information only.
- Do not use production credentials or expose secret keys.
- An administrator account must be assigned securely through the database, not through public student registration.

## Author

**Jaymes Digital**

Campus Meet Mini — Student Connect

© 2026 James Digital. All rights reserved.
