"""LibStack — Library Management API built with FastAPI."""

from datetime import datetime
from fastapi import FastAPI, Request, Depends, Form, HTTPException
from fastapi.responses import HTMLResponse, RedirectResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from sqlalchemy.orm import Session
from passlib.hash import bcrypt
from itsdangerous import URLSafeSerializer

from database import engine, get_db, Base
from models import User, Book, Checkout, Rating
from seed_data import seed_books
from recommender import get_recommendations

app = FastAPI(title="LibStack", version="1.0.0")
app.mount("/static", StaticFiles(directory="static"), name="static")
templates = Jinja2Templates(directory="templates")

SECRET_KEY = "libstack-secret-change-in-production"
signer = URLSafeSerializer(SECRET_KEY)


# ---------------------------------------------------------------------------
# Startup
# ---------------------------------------------------------------------------
@app.on_event("startup")
def on_startup():
    Base.metadata.create_all(bind=engine)
    db = next(get_db())
    seed_books(db)
    db.close()


# ---------------------------------------------------------------------------
# Session helpers
# ---------------------------------------------------------------------------
def _set_user_cookie(response, user_id: int):
    token = signer.dumps({"uid": user_id})
    response.set_cookie("session", token, httponly=True, max_age=86400)


def _get_current_user(request: Request, db: Session) -> User | None:
    token = request.cookies.get("session")
    if not token:
        return None
    try:
        data = signer.loads(token)
        return db.get(User, data["uid"])
    except Exception:
        return None


# ---------------------------------------------------------------------------
# Pages
# ---------------------------------------------------------------------------
@app.get("/", response_class=HTMLResponse)
def home(request: Request):
    return RedirectResponse("/login")


@app.get("/login", response_class=HTMLResponse)
def login_page(request: Request, db: Session = Depends(get_db)):
    user = _get_current_user(request, db)
    if user:
        return RedirectResponse("/dashboard")
    return templates.TemplateResponse("login.html", {"request": request})


@app.get("/register", response_class=HTMLResponse)
def register_page(request: Request, db: Session = Depends(get_db)):
    user = _get_current_user(request, db)
    if user:
        return RedirectResponse("/dashboard")
    return templates.TemplateResponse("register.html", {"request": request})


@app.get("/dashboard", response_class=HTMLResponse)
def dashboard(request: Request, db: Session = Depends(get_db)):
    user = _get_current_user(request, db)
    if not user:
        return RedirectResponse("/login")
    active_checkouts = (
        db.query(Checkout)
        .filter(Checkout.user_id == user.id, Checkout.returned == False)
        .all()
    )
    past_checkouts = (
        db.query(Checkout)
        .filter(Checkout.user_id == user.id, Checkout.returned == True)
        .order_by(Checkout.return_date.desc())
        .limit(10)
        .all()
    )
    return templates.TemplateResponse(
        "dashboard.html",
        {
            "request": request,
            "user": user,
            "active_checkouts": active_checkouts,
            "past_checkouts": past_checkouts,
        },
    )


@app.get("/books", response_class=HTMLResponse)
def books_page(
    request: Request,
    genre: str = "",
    q: str = "",
    db: Session = Depends(get_db),
):
    user = _get_current_user(request, db)
    if not user:
        return RedirectResponse("/login")
    query = db.query(Book)
    if genre:
        query = query.filter(Book.genre == genre)
    if q:
        query = query.filter(
            Book.title.ilike(f"%{q}%") | Book.author.ilike(f"%{q}%")
        )
    books = query.order_by(Book.title).all()
    genres = sorted({b.genre for b in db.query(Book).all()})
    return templates.TemplateResponse(
        "books.html",
        {"request": request, "user": user, "books": books, "genres": genres, "selected_genre": genre, "search": q},
    )


@app.get("/chatbot", response_class=HTMLResponse)
def chatbot_page(request: Request, db: Session = Depends(get_db)):
    user = _get_current_user(request, db)
    if not user:
        return RedirectResponse("/login")
    return templates.TemplateResponse("chatbot.html", {"request": request, "user": user})


# ---------------------------------------------------------------------------
# Auth actions
# ---------------------------------------------------------------------------
@app.post("/auth/register")
def register_action(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    full_name: str = Form(...),
    email: str = Form(...),
    db: Session = Depends(get_db),
):
    if db.query(User).filter((User.username == username) | (User.email == email)).first():
        return templates.TemplateResponse(
            "register.html",
            {"request": request, "error": "Username or email already taken."},
        )
    user = User(
        username=username,
        password_hash=bcrypt.hash(password),
        full_name=full_name,
        email=email,
    )
    db.add(user)
    db.commit()
    db.refresh(user)
    response = RedirectResponse("/dashboard", status_code=303)
    _set_user_cookie(response, user.id)
    return response


@app.post("/auth/login")
def login_action(
    request: Request,
    username: str = Form(...),
    password: str = Form(...),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.username == username).first()
    if not user or not bcrypt.verify(password, user.password_hash):
        return templates.TemplateResponse(
            "login.html",
            {"request": request, "error": "Invalid username or password."},
        )
    response = RedirectResponse("/dashboard", status_code=303)
    _set_user_cookie(response, user.id)
    return response


@app.get("/auth/logout")
def logout():
    response = RedirectResponse("/login")
    response.delete_cookie("session")
    return response


# ---------------------------------------------------------------------------
# Checkout
# ---------------------------------------------------------------------------
@app.post("/checkout/{book_id}")
def checkout_book(
    book_id: int,
    request: Request,
    library_card: str = Form(...),
    db: Session = Depends(get_db),
):
    user = db.query(User).filter(User.library_card == library_card).first()
    if not user:
        raise HTTPException(status_code=404, detail="Library card not found.")

    book = db.get(Book, book_id)
    if not book:
        raise HTTPException(status_code=404, detail="Book not found.")

    already = (
        db.query(Checkout)
        .filter(Checkout.user_id == user.id, Checkout.book_id == book_id, Checkout.returned == False)
        .first()
    )
    if already:
        return JSONResponse({"success": False, "message": "You already have this book checked out."})

    if book.copies_available < 1:
        return JSONResponse({"success": False, "message": f"Sorry, \"{book.title}\" is not available right now. All copies are checked out."})

    book.copies_available -= 1
    checkout = Checkout(user_id=user.id, book_id=book_id)
    db.add(checkout)
    db.commit()
    return JSONResponse({"success": True, "message": f"Successfully checked out \"{book.title}\". Due back in 14 days!"})


# ---------------------------------------------------------------------------
# Return
# ---------------------------------------------------------------------------
@app.post("/return/{checkout_id}")
def return_book(
    checkout_id: int,
    request: Request,
    rating: float = Form(None),
    comment: str = Form(None),
    db: Session = Depends(get_db),
):
    user = _get_current_user(request, db)
    if not user:
        return JSONResponse({"success": False, "message": "Not logged in."}, status_code=401)

    checkout = db.get(Checkout, checkout_id)
    if not checkout or checkout.user_id != user.id:
        return JSONResponse({"success": False, "message": "Checkout not found."}, status_code=404)

    if checkout.returned:
        return JSONResponse({"success": False, "message": "Already returned."})

    checkout.returned = True
    checkout.return_date = datetime.utcnow()

    book = db.get(Book, checkout.book_id)
    book.copies_available += 1

    if rating is not None and 1 <= rating <= 5:
        new_rating = Rating(
            user_id=user.id,
            book_id=checkout.book_id,
            rating=rating,
            comment=comment if comment else None,
        )
        db.add(new_rating)

    db.commit()
    return JSONResponse({"success": True, "message": f"\"{book.title}\" returned successfully!"})


# ---------------------------------------------------------------------------
# Chatbot API
# ---------------------------------------------------------------------------
@app.post("/api/chat")
def chat_endpoint(
    request: Request,
    message: str = Form(...),
    db: Session = Depends(get_db),
):
    user = _get_current_user(request, db)
    if not user:
        return JSONResponse({"reply": "Please log in first."}, status_code=401)
    reply = get_recommendations(db, user.id, message)
    return JSONResponse({"reply": reply})
