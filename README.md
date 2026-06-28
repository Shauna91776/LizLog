# LizLog — Issue Tracking API (MVP)

## 📌 Overview

LizLog is a lightweight backend issue tracking system built with FastAPI. It allows users to create and manage issues, while supporting role-based access control for administrators.

The system demonstrates core backend engineering concepts including authentication, authorization, REST API design, and database persistence.

---

## 🚀 Features

### 👤 User Features

* Register and login
* Create issues
* View only their own issues
* Update their own issues
* Delete their own issues

### 🛠 Admin Features

* View all issues in the system
* Update any issue
* Delete any issue

### 🔐 Security

* JWT-based authentication
* Role-based access control (user/admin)
* Ownership-based permissions

---

## 🧱 Tech Stack

* Python
* FastAPI
* SQLAlchemy
* SQLite
* Passlib (password hashing)
* Uvicorn

---

## 📂 Project Structure

* `main.py` — app entry point
* `routers/` — API routes
* `services/` — business logic layer
* `models.py` — database models
* `schemas/` — request/response validation
* `auth/` — authentication & security logic
* `database.py` — database setup

---

## ⚙️ Setup & Run

### 1. Create virtual environment

```bash
python -m venv venv
```

### 2. Activate environment

```bash
venv\Scripts\activate
```

### 3. Install dependencies

```bash
pip install fastapi uvicorn sqlalchemy python-jose passlib[bcrypt] python-multipart
```

### 4. Run server

```bash
python -m uvicorn main:app --reload
```

### 5. Open API docs

```
http://127.0.0.1:8000/docs
```

---

## 🧪 API Endpoints

### Auth

* POST `/users` — create user
* POST `/login` — login user

### Issues

* POST `/issues` — create issue
* GET `/issues` — admin sees all, users see own
* GET `/my-issues` — user-only issues
* GET `/issues/{id}` — view single issue (secured)
* PUT `/issues/{id}` — update issue (secured)
* DELETE `/issues/{id}` — delete issue (secured)

---

## 🧠 Key Learning Outcomes

* REST API design
* Authentication (JWT/session-style)
* Role-based authorization
* Database persistence with SQLAlchemy
* Backend architecture separation (routes vs services)

---

## 📌 Notes

* Admin privileges are controlled via `role` field in the User model
* Database uses SQLite for simplicity
* This is an MVP backend system (frontend not included yet)
