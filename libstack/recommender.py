"""
Content-based book recommendation engine.

Uses genre affinity from user ratings, keyword analysis from comments,
and community ratings to suggest books the user hasn't read yet.
"""

from collections import defaultdict
from sqlalchemy.orm import Session
from models import Book, Rating, Checkout


# Keywords mapped to genres for intent detection
GENRE_KEYWORDS: dict[str, list[str]] = {
    "Science Fiction": ["sci-fi", "space", "future", "robots", "alien", "cyberpunk", "dystopia", "technology"],
    "Fantasy": ["magic", "dragons", "quest", "wizard", "sword", "elves", "kingdom", "epic"],
    "Mystery": ["mystery", "detective", "crime", "whodunit", "clues", "suspense"],
    "Thriller": ["thriller", "suspense", "spy", "chase", "tension", "conspiracy"],
    "Romance": ["romance", "love", "relationship", "heart", "passion", "dating"],
    "Horror": ["horror", "scary", "creepy", "ghost", "dark", "haunted", "supernatural"],
    "Historical Fiction": ["history", "war", "historical", "period", "wwii", "ancient", "civil war"],
    "Non-Fiction": ["non-fiction", "nonfiction", "true", "real", "factual", "documentary"],
    "Biography": ["biography", "memoir", "life story", "autobiography"],
    "Self-Help": ["self-help", "motivation", "habits", "productivity", "improvement", "growth"],
    "Poetry": ["poetry", "poems", "verse", "lyrical"],
    "Graphic Novel": ["graphic novel", "comic", "manga", "illustrated"],
    "Young Adult": ["young adult", "ya", "teen", "coming of age", "adolescent"],
    "Philosophy": ["philosophy", "ethics", "stoic", "meaning", "existence", "thinking"],
    "Science": ["science", "physics", "biology", "chemistry", "cosmos", "evolution"],
    "Classics": ["classic", "literary", "timeless", "canonical"],
    "Fiction": ["fiction", "novel", "story", "literary fiction", "narrative"],
}

GREETING_KEYWORDS = ["hi", "hello", "hey", "greetings", "howdy", "sup"]
RECOMMEND_KEYWORDS = ["recommend", "suggest", "what should", "any good", "something to read", "book for me", "looking for"]


def _detect_genres_from_message(message: str) -> list[str]:
    lower = message.lower()
    found = []
    for genre, keywords in GENRE_KEYWORDS.items():
        if any(kw in lower for kw in keywords):
            found.append(genre)
    return found


def _get_user_genre_affinity(db: Session, user_id: int) -> dict[str, float]:
    """Build a genre -> average rating map from the user's history."""
    ratings = db.query(Rating).filter(Rating.user_id == user_id).all()
    genre_scores: dict[str, list[float]] = defaultdict(list)
    for r in ratings:
        book = db.get(Book, r.book_id)
        if book:
            genre_scores[book.genre].append(r.rating)
    return {g: sum(s) / len(s) for g, s in genre_scores.items()}


def _books_user_has_read(db: Session, user_id: int) -> set[int]:
    checkouts = db.query(Checkout).filter(
        Checkout.user_id == user_id,
        Checkout.returned == True,
    ).all()
    return {c.book_id for c in checkouts}


def _community_avg(db: Session, book_id: int) -> float:
    ratings = db.query(Rating).filter(Rating.book_id == book_id).all()
    if not ratings:
        return 3.0
    return sum(r.rating for r in ratings) / len(ratings)


def get_recommendations(db: Session, user_id: int, message: str) -> str:
    lower = message.lower().strip()

    if any(g in lower for g in GREETING_KEYWORDS):
        return (
            "Hello! I'm your LibStack reading assistant. "
            "Tell me what kind of books you enjoy — a genre, a mood, or just say "
            "'recommend something' and I'll pick based on your reading history!"
        )

    read_ids = _books_user_has_read(db, user_id)
    affinity = _get_user_genre_affinity(db, user_id)
    requested_genres = _detect_genres_from_message(message)

    candidates = db.query(Book).filter(Book.copies_available > 0).all()
    candidates = [b for b in candidates if b.id not in read_ids]

    if not candidates:
        return "It looks like you've read everything we have available right now — impressive! Check back soon for new arrivals."

    if requested_genres:
        genre_matches = [b for b in candidates if b.genre in requested_genres]
        if genre_matches:
            candidates = genre_matches

    def score(book: Book) -> float:
        s = _community_avg(db, book.id)
        if book.genre in affinity:
            s += affinity[book.genre] * 0.5
        return s

    candidates.sort(key=score, reverse=True)
    top = candidates[:5]

    if not top:
        return "I couldn't find a strong match right now. Try telling me a genre you like — for example, 'I love science fiction' or 'something scary'."

    lines = ["Here are some books I think you'll enjoy:\n"]
    for i, book in enumerate(top, 1):
        avg = _community_avg(db, book.id)
        stars = f"{'★' * int(round(avg))}{'☆' * (5 - int(round(avg)))}" if avg else "No ratings yet"
        lines.append(f"**{i}. {book.title}** by {book.author}")
        lines.append(f"   Genre: {book.genre} | Community rating: {stars} ({avg:.1f}/5)")
        lines.append(f"   _{book.description}_\n")

    if affinity:
        fav_genre = max(affinity, key=affinity.get)
        lines.append(f"Based on your ratings, you seem to enjoy **{fav_genre}** — I weighted those higher!")

    return "\n".join(lines)
