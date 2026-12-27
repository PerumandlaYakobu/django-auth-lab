# Django Auth Lab (Single Project, Multiple Auth Apps, SQLite)

A simple Django + Django REST Framework project demonstrating **5 authentication methods** inside **separate Django apps**, backed only by **SQLite (`db.sqlite3`)**, with a built-in HTML/CSS/JS frontend to **add and delete data** and inspect every API response.

## Apps & Authentication Methods

| App | URL Prefix | Auth Strategy | How it Works |
| --- | --- | --- | --- |
| `basic_auth_app` | `/api/basic/` | **Global Basic Auth** | No `authentication_classes` on views — inherits `REST_FRAMEWORK["DEFAULT_AUTHENTICATION_CLASSES"] = [BasicAuthentication]` from `settings.py`. |
| `view_specific_app` | `/api/view-specific/` | **View-Specific Auth** | Overrides global settings per view: `GET /public/` (`AllowAny`), `GET /items/` (public), `POST /items/` (`Session` or `Basic`), `DELETE /items/<id>/` (`Token` or `JWT` only). |
| `token_auth_app` | `/api/token/` | **Token Auth** | Uses `rest_framework.authtoken` stored in SQLite (`authtoken_token`). Header: `Authorization: Token <key>`. |
| `session_auth_app` | `/api/session/` | **Session Auth** | Uses Django sessions stored in SQLite (`django_session`) + `X-CSRFToken` header on unsafe methods. |
| `jwt_auth_app` | `/api/jwt/` | **JWT Auth** | Uses `djangorestframework-simplejwt` (`access` + `refresh` tokens). Header: `Authorization: Bearer <access>`. |
| `core` | `/` | **Frontend & Model** | Shared `Item` model, user registration (`/api/register/`), read-only SQLite overview (`/api/overview/`), and HTML dashboard. |

## Pre-Seeded Users (in `db.sqlite3`)

- Regular demo user: `demo` / `demo1234`
- Admin superuser: `admin` / `admin1234` (access `/admin/`)

You can also create new users from the **+ Register New User** button in the UI.

## How to Run

```bash
cd django_auth_lab
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

Open **http://127.0.0.1:8000/** in your browser.
