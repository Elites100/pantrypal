# 🥕 PantryPal: Food Inventory & Expiration Tracker

Track what's in your kitchen, see what's about to expire, build a shopping list, and get meal ideas that use up ingredients before they go bad.

**Stack:** React (Vite) · Django REST Framework · JWT auth · PostgreSQL (SQLite for zero-setup dev)

## Features

| Requirement | Where it lives |
|---|---|
| Registration & login (JWT, auto-refresh) | `backend/pantry/views.py` (`RegisterView`), `frontend/src/api.js`, `pages/AuthPage.jsx` |
| Add / edit / delete items (CRUD) | `PantryItemViewSet`, `pages/Pantry.jsx`, `components/ItemForm.jsx` |
| Expiration tracking (computed status: fresh / expiring soon / expired) | `PantryItem.status` in `models.py` |
| Dashboard of items expiring soon | `/api/pantry/expiring/`, `/api/pantry/summary/`, `pages/Dashboard.jsx` |
| Search & filter | `filters.py` (`?search=`, `?category=`, `?location=`, `?expiring_within=`, `?expired=`) |
| Shopping list + "move bought items to pantry" | `ShoppingListViewSet.move_checked`, `pages/Shopping.jsx` |
| Meal suggestions from your ingredients | `recipes.py`, `/api/meals/`, `pages/Meals.jsx` |
| Date-based notifications | `manage.py send_expiry_alerts` (daily email) |
| Recipe API stretch goal | Spoonacular integration in `recipes.py` (optional key) |

## Quick start (no database install needed)

You need Python 3.11+ and Node 20+. 
Instructions for power shell

### 1. Backend
```bash
cd backend
python -m venv .venv                # Windows: .venv\Scripts\activate for linux (python -m venv .venv && source .venv/bin/activate)
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
python manage.py migrate
python manage.py seed_demo          # optional: demo user + sample data (demo / demopass123)
python manage.py runserver          # http://localhost:8000
```

### 2. Frontend (second terminal)
```bash
cd frontend
npm install
npm run dev                         # http://localhost:5173
```

Open http://localhost:5173 and log in with `demo` / `demopass123`, or register a new account.

### Tests
```bash
cd backend && python manage.py test     # 12 tests: auth, CRUD, user isolation, filters, shopping, meals
```

## Using PostgreSQL

SQLite is used by default. To switch to PostgreSQL, create a database and set these env vars before running Django:

```bash
export POSTGRES_DB=pantrypal POSTGRES_USER=postgres POSTGRES_PASSWORD=yourpassword POSTGRES_HOST=localhost
python manage.py migrate
```

## Optional configuration

| Env var | Purpose |
|---|---|
| `SPOONACULAR_API_KEY` | Use Spoonacular's find-by-ingredients API instead of the built-in recipe book. Falls back automatically if the call fails. |
| `DJANGO_SECRET_KEY` | **Set this in production.** |
| `DJANGO_DEBUG` | `0` in production. |
| `CORS_ALLOWED_ORIGINS` | Comma-separated frontend origins. |
| `VITE_API_URL` (frontend) | API base URL. Defaults to `/api` for same-origin deployment; set `http://localhost:8000/api` for the separate local backend. |

### Expiry email alerts
```bash
python manage.py send_expiry_alerts --days 3
```
In development (`DJANGO_DEBUG=1`, the default) emails print to the console, so you can see the output without an email server. In production set `DJANGO_DEBUG=0` plus `EMAIL_HOST`, `EMAIL_HOST_USER`, `EMAIL_HOST_PASSWORD`. Schedule it daily with cron (`0 8 * * * ...`) or Celery beat.

## API reference

All endpoints are under `/api/` and (except auth) require `Authorization: Bearer <access token>`.

| Method | Path | Notes |
|---|---|---|
| POST | `/auth/register/` | `{username, email, password}` |
| POST | `/auth/login/` | returns `{access, refresh}` |
| POST | `/auth/refresh/` | `{refresh}` → new access |
| GET/POST | `/pantry/` | list supports search, filters, `ordering=` |
| GET/PATCH/DELETE | `/pantry/{id}/` | |
| GET | `/pantry/expiring/?days=7` | expired + expiring within N days |
| GET | `/pantry/summary/` | counts for dashboard tiles |
| GET/POST | `/shopping-list/` | |
| PATCH/DELETE | `/shopping-list/{id}/` | |
| POST | `/shopping-list/move-checked/` | moves checked items into pantry |
| GET | `/meals/` | ranked recipe suggestions |

## Design notes (good things to talk about in an interview)

- **Per-user data isolation:** every queryset is filtered by `request.user`, so another user's item returns 404, not 403 (it doesn't reveal that the item exists). There's a test for this.
- **Computed expiry status:** derived from dates at read time rather than stored, so it never goes stale.
- **Meal ranking:** score = fraction of ingredients you have + a bonus for each ingredient that expires within 5 days. Expired items are excluded.
- **Token refresh:** the API client retries once after refreshing an expired access token, and sends the user to login if the refresh fails.

## Ideas to extend

- Barcode scanning to add items (e.g. Open Food Facts API)
- Celery beat for scheduled alerts; push or SMS notifications
- Shared household pantries
- Docker Compose with Postgres + Nginx
- Frontend tests (Vitest + Testing Library)
