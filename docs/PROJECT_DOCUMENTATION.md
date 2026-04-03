# Smart Locker Backend Documentation

## 1. Project Overview

This project is a Django REST Framework backend for a smart locker reservation system. It provides:

- user registration and login with JWT authentication
- role-based access control for admin and normal users
- locker management
- reservation creation, listing, viewing, and release

The codebase is organized as a Django project named `Main` with feature apps under `apps/`.

## 2. Technology Stack

- Python
- Django
- Django REST Framework
- Simple JWT
- MySQL

## 3. High-Level Architecture

Main modules:

- `Main/`
  - global project settings and root URL configuration
- `apps/authentication/`
  - registration, login, and token refresh endpoints
- `apps/user/`
  - custom user model and current-user endpoint
- `apps/locker/`
  - locker model, serializer, and management endpoints
- `apps/reservations/`
  - reservation model, serializer, and reservation endpoints

Request flow:

1. Client sends credentials to the authentication endpoints.
2. Server returns JWT access and refresh tokens.
3. Client sends `Authorization: Bearer <token>` for protected endpoints.
4. Permissions are enforced based on authentication state and user role.

## 4. Project Structure

```text
backend/
|-- manage.py
|-- Main/
|   |-- settings.py
|   |-- urls.py
|   |-- asgi.py
|   `-- wsgi.py
|-- apps/
|   |-- authentication/
|   |-- user/
|   |-- locker/
|   `-- reservations/
`-- .env
```

## 5. Configuration

### 5.1 Installed Apps

Core installed apps include:

- `django.contrib.*`
- `rest_framework`
- `apps.authentication`
- `apps.user`
- `apps.reservations`
- `apps.locker`

### 5.2 Database

The project is configured to use MySQL with database name:

- `smart_locker_key_2`

Connection variables are also present in `.env`, but `Main/settings.py` currently defines the database connection directly in code.

### 5.3 Authentication

The backend uses JWT authentication via `rest_framework_simplejwt`.

JWT settings currently configured:

- access token lifetime: 1 day
- refresh token lifetime: 5 days
- header type: `Bearer`

### 5.4 Custom User Model

The project uses:

- `AUTH_USER_MODEL = 'user.User'`

This means migrations and authentication are built around the custom `User` model in `apps/user/models.py`.

## 6. Data Model

### 6.1 User

Model: `apps.user.models.User`

Important fields:

- inherited Django `AbstractUser` fields such as `username` and `password`
- `role`: either `admin` or `user`

Default role:

- `user`

### 6.2 Admin

Model: `apps.user.models.Admin`

Purpose:

- optional one-to-one admin profile linked to `User`

Important fields:

- `user`
- `name`
- `created_at`
- `updated_at`

### 6.3 Locker

Model: `apps.locker.models.Locker`

Fields:

- `locker_number`
- `location`
- `capacity`
- `price_per_day`
- `status`
- `created_at`
- `updated_at`

Possible `status` values:

- `available`
- `reserved`

### 6.4 Reservation

Model: `apps.reservations.models.Reservation`

Fields:

- `user`
- `locker`
- `start_date`
- `end_date`
- `created_at`

Business meaning:

- each reservation links one user to one locker for a date range

## 7. Permissions and Roles

Custom permissions are defined in `apps/user/permissions.py`.

### 7.1 Admin

Admins can:

- create lockers
- update lockers
- delete lockers
- view all reservations

### 7.2 Normal User

Normal users can:

- register and log in
- fetch their own profile
- list lockers after authentication
- create reservations
- view only their own reservations
- release their own reservations

## 8. API Base Routes

Root routing is defined in `Main/urls.py`.

Base prefixes:

- `/api/auth/`
- `/api/user/`
- `/api/reservations/`
- `/api/lockers/`

## 9. API Endpoints

### 9.1 Authentication Endpoints

Base path: `/api/auth/`

#### `POST /api/auth/register/`

Purpose:

- create a new user account

Request body:

```json
{
  "username": "john",
  "password": "secret123"
}
```

Response:

- `201 Created` on success
- returns username, role, refresh token, and access token

#### `POST /api/auth/login/`

Purpose:

- authenticate an existing user

Request body:

```json
{
  "username": "john",
  "password": "secret123"
}
```

Response:

- `200 OK` on success
- returns refresh token, access token, and role

#### `POST /api/auth/refresh/`

Purpose:

- issue a new access token using a valid refresh token

### 9.2 User Endpoints

Base path: `/api/user/`

#### `GET /api/user/me/`

Purpose:

- return details for the authenticated user

Response fields:

- `id`
- `username`
- `role`

Authentication:

- required

### 9.3 Locker Endpoints

Base path: `/api/lockers/`

Important note:

- the routed viewset requires authentication even for listing and retrieving lockers
- create, update, patch, and delete operations additionally require admin role

#### `GET /api/lockers/`

Purpose:

- list all lockers

Authentication:

- required

Response:

- wrapped in `{ "message": "...", "data": [...] }`

#### `POST /api/lockers/`

Purpose:

- create a new locker

Authentication:

- authenticated admin required

Example request:

```json
{
  "locker_number": "L-101",
  "location": "First Floor",
  "capacity": 2,
  "price_per_day": "150.00"
}
```

Validation rules:

- `capacity` must be greater than 0
- `price_per_day` must be greater than 0

#### `GET /api/lockers/<id>/`

Purpose:

- fetch one locker

Authentication:

- required

#### `PUT /api/lockers/<id>/`

Purpose:

- update a locker

Authentication:

- authenticated admin required

#### `PATCH /api/lockers/<id>/`

Purpose:

- partially update a locker

Authentication:

- authenticated admin required

#### `DELETE /api/lockers/<id>/`

Purpose:

- delete a locker if it has no reservations

Authentication:

- authenticated admin required

Protection rule:

- deletion is blocked when at least one reservation exists for the locker

### 9.4 Reservation Endpoints

Base path: `/api/reservations/`

Authentication:

- required for all reservation endpoints

#### `GET /api/reservations/`

Purpose:

- list reservations

Behavior:

- admin receives all reservations
- normal user receives only their own reservations

#### `POST /api/reservations/`

Purpose:

- create a reservation for the authenticated user

Example request:

```json
{
  "locker": 1,
  "start_date": "2026-04-10",
  "end_date": "2026-04-12"
}
```

Validation rules:

- `end_date` must be after `start_date`
- overlapping reservations for the same locker are rejected

On success:

- a reservation is created
- the locker status is updated to `reserved`

#### `GET /api/reservations/<id>/`

Purpose:

- retrieve one reservation

Behavior:

- admin can access any reservation
- normal user can access only their own reservation because queryset filtering is role-based

#### `PUT /api/reservations/<id>/release/`

Purpose:

- release a reservation

Behavior:

- deletes the reservation
- changes the locker status back to `available` if no other reservations remain for that locker

## 10. Serializer Rules

### 10.1 RegisterSerializer

- creates a new user using `create_user`
- forces the default role from the model field
- returns role as read-only

### 10.2 LoginSerializer

- authenticates with username and password
- raises validation error for invalid credentials

### 10.3 LockerSerializer

- exposes all locker model fields
- keeps `id`, `status`, `created_at`, and `updated_at` read-only
- validates positive `capacity`
- validates positive `price_per_day`

### 10.4 ReservationSerializer

- exposes related locker details such as locker number and location
- computes reservation duration using a `days` field
- rejects invalid date ranges
- rejects overlapping reservations for the same locker

## 11. Business Rules

Current business logic implemented in the codebase:

- newly registered users receive the default role `user`
- only admins can manage lockers
- only authenticated users can use locker and reservation APIs
- reservation creation updates locker status to `reserved`
- reservation release may restore locker status to `available`
- overlapping reservation windows are prevented
- lockers with reservations cannot be deleted

## 12. Example Authentication Flow

1. Register a user with `POST /api/auth/register/`.
2. Log in with `POST /api/auth/login/`.
3. Copy the returned access token.
4. Send protected requests with:

```http
Authorization: Bearer <access_token>
```

5. Refresh the access token with `POST /api/auth/refresh/` when needed.

## 13. Development Setup

Typical local setup:

1. Create and activate a virtual environment.
2. Install project dependencies.
3. Ensure MySQL is running.
4. Create the `smart_locker_key_2` database.
5. Update credentials if needed.
6. Run migrations.
7. Start the development server.

Typical commands:

```bash
python -m venv venv
venv\Scripts\activate
pip install django djangorestframework djangorestframework-simplejwt mysqlclient
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

## 14. Current Gaps and Risks

Based on the current repository state:

- `SECRET_KEY` and database credentials are hardcoded in `Main/settings.py`
- `.env` exists but is not wired into settings
- test files exist but do not contain real automated tests
- older APIView implementations remain in the repo alongside the active viewsets, which can confuse future maintenance
- no requirements file was found in the repository root

## 15. Recommended Improvements

- move secrets and database configuration fully to environment variables
- add a `requirements.txt` or `pyproject.toml`
- add automated tests for authentication, locker permissions, and reservation overlap rules
- remove or clearly label unused legacy view classes
- add API schema generation with Swagger or Redoc for easier client integration

## 16. Summary

This backend provides a clean foundation for a smart locker booking system with:

- JWT-based authentication
- custom role-aware users
- admin-controlled locker management
- reservation lifecycle handling
- date-overlap validation for bookings

The project is already structured into clear domain apps and can be improved further by tightening configuration security, consolidating duplicate code paths, and adding automated tests.
