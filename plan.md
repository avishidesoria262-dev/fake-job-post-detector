# Implementation Plan — Intro Splash, User Onboarding & Auth Backend

## Overview
Add an introductory animated logo sequence, an emerald-tinted user account creation/sign-in flow (`name`, `phone`, `email`, `age`), persistent SQLite backend storage, and a sidebar Logout action while preserving the Green Fresh Security Operations Dashboard and ML `/predict` workflow.

## 1. Backend Changes ([app.py](file:///c:/Users/avish/OneDrive/Desktop/fake%20job%20post%20detector/app.py)) — Completed
- **SQLite Storage (`users.db`):** Initialized a `users` table (`id`, `name`, `phone`, `email` UNIQUE, `age`, `created_at`) using Python's built-in `sqlite3` with a context-managed connection helper that commits and closes cleanly.
- **Pydantic Models:**
  - `UserRegister`: `name` (1–100 chars), `phone` (5–25 chars), `email` (validated email format), `age` (int, 13–120).
  - `UserLogin`: `email`.
- **Endpoints:**
  - `POST /auth/register` — Creates a new user account in `users.db` (returns `409 Conflict` if email already exists).
  - `POST /auth/login` — Looks up an existing user by `email` (returns `404` if not found).
  - `POST /auth/logout` — Acknowledges session sign-out (`{"status": "logged_out"}`).

## 2. Frontend Changes ([index.html](file:///c:/Users/avish/OneDrive/Desktop/fake%20job%20post%20detector/index.html), [logo.svg](file:///c:/Users/avish/OneDrive/Desktop/fake%20job%20post%20detector/logo.svg)) — Completed
- **Custom Logo & Lucide Icons:** Updated [logo.svg](file:///c:/Users/avish/OneDrive/Desktop/fake%20job%20post%20detector/logo.svg) to the navy/blue shield + briefcase + orbit swoosh + red 4-point star emblem and standardized UI icons on Lucide Icons (`lucide.min.js`).
- **Introductory Logo Animation:**
  - Full-screen forest-green splash overlay shown on initial visit (when not already signed in), with a **Skip** button and **Replay Intro** option in Settings.
  - Large (`210×210px`) sequential SVG build-up of the shield, briefcase, blue orbit swoosh, and red 4-point star followed by a single smooth bounce before revealing the onboarding screen.
- **Emerald-Tinted Create Account / Sign In Interface:**
  - Emerald-tinted backdrop (`#E3F6ED` → `#CBEFDF` → `#F1FBF6` in light mode; `#0A251D` → `#10362B` in dark mode) and soft mint-emerald card (`#F4FBF7`) collecting **Name**, **Phone No.**, **Age**, and **Email** (`POST /auth/register`), with a toggle to **Sign in** by email (`POST /auth/login`) for returning users.
  - Stores the active user profile in `localStorage` (`fj_active_user_v1`) so refreshes keep the user signed in.
- **Sidebar User Profile & Logout Button:**
  - Displays the signed-in user's name, email, and age in the sidebar footer alongside a **Logout** button (`POST /auth/logout` + clears local session + returns to the sign-in screen).

## 3. Verification — Completed
- Added unit tests in [tests/test_app.py](file:///c:/Users/avish/OneDrive/Desktop/fake%20job%20post%20detector/tests/test_app.py) covering registration, duplicate email handling, login, missing user handling, validation, and logout.
- Verified `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`: **8/8 tests passed (`OK`)**.
- Verified live FastAPI server on `http://127.0.0.1:8000` (`GET /`, `GET /logo.svg`, and emerald-tinted auth UI all returning `200 OK`).
