# Document Management and Notification System

A FastAPI + PostgreSQL backend demonstrating JWT authentication, role-based access control,
document upload/download, approval workflow, and in-app notifications.

## Features
- User registration and OAuth2 password login (email is entered in the username field).
- JWT-protected endpoints.
- Roles: admin, manager, employee.
- Permission-based access control.
- Upload, list, download, approve and delete documents.
- In-app notifications.
- PostgreSQL, SQLAlchemy and Alembic.
- Docker Compose support.

## 1. Local setup (Ubuntu)

Create and activate a virtual environment:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env`, generate a secret, and update `SECRET_KEY`:

```bash
cp .env.example .env
openssl rand -hex 32
```

Make sure PostgreSQL is running and the database/user in `DATABASE_URL` exist.
The sample values in `.env.example` match the supplied Docker Compose database service.

Start PostgreSQL only with Docker:

```bash
docker compose up -d db
```

Start the API:

```bash
uvicorn app.main:app --reload
```

Open http://127.0.0.1:8000/docs.

On first startup, the application creates the tables, default roles/permissions,
and the initial admin user using `ADMIN_EMAIL` and `ADMIN_PASSWORD`.
Change the sample admin password before using this outside local development.

## 2. Docker setup

```bash
cp .env.example .env
# Set SECRET_KEY to a secure random value.
docker compose up --build
```

Open http://127.0.0.1:8000/docs.

## 3. Test the API

1. Login at `POST /auth/login`. OAuth2 form fields are `username` (enter the email) and `password`.
2. Copy `access_token`.
3. Click Authorize in Swagger and enter the token (or `Bearer <token>` if prompted).
4. Register employees at `POST /auth/register`; new registrations receive the employee role.
5. Use the seeded admin account to manage users/roles and permissions.
6. Upload a document using `POST /documents/upload` as an authenticated user.
7. Managers/admins can view all documents and approve documents.
8. Users can view their own notifications at `/notifications/`.

## Default role permissions

- admin: user:manage, role:manage, document:upload, document:view_all, document:approve
- manager: document:upload, document:view_all, document:approve
- employee: document:upload

## Important notes

- Files are stored on the local filesystem in `UPLOAD_DIR`; PostgreSQL stores file metadata.
- This starter validates MIME type and size. For production, inspect file signatures/content,
  scan uploads for malware, use private object storage, rate-limit endpoints, and use HTTPS.
- In-app notifications are implemented. SMTP/email delivery is not configured in this starter.
- For production migrations, generate and review Alembic revisions and run `alembic upgrade head`.
  The application currently calls `create_all` at startup to make local first-run setup easy.
- Do not commit `.env`, uploaded documents, or real credentials.
