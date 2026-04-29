# LibStack — Library Management System

A full-stack library management application built with **FastAPI**, **PostgreSQL**, and **Jinja2** templates.

## Features

- **User Registration & Login** — Create an account and receive a unique library card
- **Browse & Search Books** — Filter by genre or search by title/author across 50+ mock books
- **Book Checkout** — Enter your library card to check out available books (14-day loan period)
- **Book Return & Rating** — Return books and optionally rate them 1–5 stars with a comment
- **Book Advisor Chatbot** — Get personalized recommendations based on your reading history, genre preferences, and community ratings

## Prerequisites

- Python 3.10+
- PostgreSQL running locally (or via Docker)

## Setup

### 1. Create the PostgreSQL database

```bash
# Connect to PostgreSQL and create the database + user
psql -U postgres -c "CREATE USER libstack_user WITH PASSWORD 'libstack_pass';"
psql -U postgres -c "CREATE DATABASE libstack_db OWNER libstack_user;"
```

Or with Docker:

```bash
docker run -d --name libstack-postgres \
  -e POSTGRES_USER=libstack_user \
  -e POSTGRES_PASSWORD=libstack_pass \
  -e POSTGRES_DB=libstack_db \
  -p 5432:5432 \
  postgres:16
```

### 2. Install dependencies

```bash
cd libstack
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Run the application

```bash
uvicorn main:app --reload
```

Open http://localhost:8000 in your browser.

### Environment Variables

| Variable | Default | Description |
|---|---|---|
| `DATABASE_URL` | `postgresql://libstack_user:libstack_pass@localhost:5432/libstack_db` | PostgreSQL connection string |

## Project Structure

```
libstack/
├── main.py              # FastAPI app & routes
├── database.py          # SQLAlchemy engine & session
├── models.py            # ORM models (User, Book, Checkout, Rating)
├── seed_data.py         # 50+ mock books across 15 genres
├── recommender.py       # Content-based recommendation engine
├── requirements.txt     # Python dependencies
├── static/
│   ├── style.css        # UI styles
│   └── app.js           # Shared JS
└── templates/
    ├── base.html        # Base layout
    ├── nav.html         # Navigation bar
    ├── login.html       # Sign-in page
    ├── register.html    # Registration page
    ├── dashboard.html   # User dashboard + return modal
    ├── books.html       # Browse/search + checkout modal
    └── chatbot.html     # Book advisor chatbot
```
