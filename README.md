# Elearning Platform API

Django REST Framework API for an e-learning platform with instructors, students, courses, lessons, and enrollments. Uses JWT auth via `djangorestframework-simplejwt`.

## Stack

- Python 3.12
- Django 6.x
- Django REST Framework
- SimpleJWT
- django-filter
- SQLite by default (PostgreSQL ready via env vars)

## Quick start

```bash
# create venv (if not already)
python3 -m venv venv
source venv/bin/activate

pip install -r requirements.txt

# migrate database
python manage.py makemigrations
python manage.py migrate

# run dev server
python manage.py runserver
```

## Environment variables (optional)

- `DJANGO_SECRET_KEY` — secret key (default dev key)
- `DJANGO_DEBUG` — `true`/`false` (default `true`)
- `DJANGO_ALLOWED_HOSTS` — comma-separated hosts (default `*`)
- `DB_ENGINE` — e.g. `django.db.backends.postgresql`
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` — DB config
- `JWT_ACCESS_MINUTES`, `JWT_REFRESH_DAYS` — token lifetimes

## Auth flow (JWT)

1. Register: `POST /api/auth/register/`
2. Login: `POST /api/auth/login/` → returns `access` + `refresh`
3. Authenticated requests: header `Authorization: Bearer <access>`
4. Refresh token: `POST /api/auth/token/refresh/`
5. Logout (blacklist refresh): `POST /api/auth/logout/` with `{ "refresh": "..." }`
6. Profile: `GET /api/auth/profile/`

### Sample payloads

- Register

```json
{
  "username": "alice",
  "email": "alice@example.com",
  "password": "StrongPass123",
  "password_confirm": "StrongPass123",
  "user_type": "student", // or "instructor"
  "bio": "Design learner",
  "profile_picture": "https://example.com/avatar.png"
}
```

- Login

```json
{ "username": "alice", "password": "StrongPass123" }
```

## Core endpoints

- Courses
  - `GET /api/courses/` — students see published; instructors see own
  - `POST /api/courses/` — instructor only
  - `GET /api/courses/{id}/` — includes lessons
  - `PUT/PATCH/DELETE /api/courses/{id}/` — instructor owner only
  - `GET/POST /api/courses/{course_id}/lessons/` — list/create lessons (owner)
- Lessons
  - `GET/PUT/PATCH/DELETE /api/lessons/{id}/` — owner; enrolled students can view
- Enrollments
  - `GET/POST /api/enrollments/` — students enroll; instructors read own course enrollments
  - `GET/PATCH/DELETE /api/enrollments/{id}/` — student-owned
- Dashboards
  - `GET /api/dashboard/student/`
  - `GET /api/dashboard/instructor/`

Filtering/search/ordering on courses:

- Filter: `?category=programming`, `?instructor=<user_id>`
- Search: `?search=python`
- Order: `?ordering=created_at` or `?ordering=price`

## Postman usage

1. Create a Postman collection with base URL `http://localhost:8000`.
2. Add an env variable `base_url = http://localhost:8000` and use `{{base_url}}` in requests.
3. Requests to add:
   - `POST {{base_url}}/api/auth/register/` (body: JSON, see sample)
   - `POST {{base_url}}/api/auth/login/` (body: JSON) → save `access` and `refresh` to env vars
   - `POST {{base_url}}/api/auth/logout/` (body: `{ "refresh": "{{refresh}}" }`)
   - `GET {{base_url}}/api/auth/profile/` (bearer `{{access}}`)
   - Courses:
     - `GET {{base_url}}/api/courses/` (bearer)
     - `POST {{base_url}}/api/courses/` (bearer; instructor) with JSON body
     - `GET {{base_url}}/api/courses/{{course_id}}/` (bearer)
     - `PUT {{base_url}}/api/courses/{{course_id}}/` (bearer; instructor owner)
     - `DELETE {{base_url}}/api/courses/{{course_id}}/` (bearer; instructor owner)
     - Lessons nested: `GET/POST {{base_url}}/api/courses/{{course_id}}/lessons/` (bearer)
   - Lessons detail: `GET/PUT/PATCH/DELETE {{base_url}}/api/lessons/{{lesson_id}}/` (bearer)
   - Enrollments:
     - `GET/POST {{base_url}}/api/enrollments/` (bearer; student for POST)
     - `GET/PATCH/DELETE {{base_url}}/api/enrollments/{{enrollment_id}}/` (bearer)
   - Dashboards:
     - `GET {{base_url}}/api/dashboard/student/` (bearer; student)
     - `GET {{base_url}}/api/dashboard/instructor/` (bearer; instructor)
4. In Postman, set “Authorization” tab to “Bearer Token” and reference `{{access}}` so you don’t repeat headers.
5. To refresh tokens, add `POST {{base_url}}/api/auth/token/refresh/` with body `{ "refresh": "{{refresh}}" }` and update `access` env var from the response.

## Testing tips

- Create one instructor and one student account for role checks.
- Verify enrollment validation: students cannot enroll twice and cannot enroll in unpublished courses.
- Lesson access: students must be enrolled; instructors limited to their own courses.

## Admin

Create a superuser for admin site:

```bash
python manage.py createsuperuser
```

Admin UI: http://localhost:8000/admin/
