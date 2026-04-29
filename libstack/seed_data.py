"""Seed the database with mock book data spanning many genres."""

import random
from sqlalchemy.orm import Session
from models import Book

BOOKS = [
    # --- Fiction / Literary Fiction ---
    {
        "title": "To Kill a Mockingbird",
        "author": "Harper Lee",
        "genre": "Fiction",
        "description": "A young girl in the Depression-era South witnesses her father defend a Black man accused of a crime he didn't commit.",
        "isbn": "978-0061120084",
    },
    {
        "title": "The Great Gatsby",
        "author": "F. Scott Fitzgerald",
        "genre": "Fiction",
        "description": "A mysterious millionaire's obsession with recapturing a lost love during the Jazz Age.",
        "isbn": "978-0743273565",
    },
    {
        "title": "One Hundred Years of Solitude",
        "author": "Gabriel García Márquez",
        "genre": "Fiction",
        "description": "The multi-generational story of the Buendía family in the mythical town of Macondo.",
        "isbn": "978-0060883287",
    },
    {
        "title": "Beloved",
        "author": "Toni Morrison",
        "genre": "Fiction",
        "description": "A formerly enslaved woman is haunted by the ghost of her deceased daughter.",
        "isbn": "978-1400033416",
    },
    # --- Science Fiction ---
    {
        "title": "Dune",
        "author": "Frank Herbert",
        "genre": "Science Fiction",
        "description": "On the desert planet Arrakis, a young noble must navigate politics and prophecy to control the most valuable substance in the universe.",
        "isbn": "978-0441013593",
    },
    {
        "title": "Neuromancer",
        "author": "William Gibson",
        "genre": "Science Fiction",
        "description": "A washed-up computer hacker is hired for one last job in a world of artificial intelligence and corporate espionage.",
        "isbn": "978-0441569595",
    },
    {
        "title": "The Left Hand of Darkness",
        "author": "Ursula K. Le Guin",
        "genre": "Science Fiction",
        "description": "An envoy visits a planet whose inhabitants can change gender, challenging notions of identity.",
        "isbn": "978-0441478125",
    },
    {
        "title": "Ender's Game",
        "author": "Orson Scott Card",
        "genre": "Science Fiction",
        "description": "A brilliant child is recruited to a military academy in space to prepare for an alien invasion.",
        "isbn": "978-0812550702",
    },
    {
        "title": "Foundation",
        "author": "Isaac Asimov",
        "genre": "Science Fiction",
        "description": "A mathematician devises a plan to preserve knowledge as the Galactic Empire crumbles.",
        "isbn": "978-0553293357",
    },
    # --- Fantasy ---
    {
        "title": "The Hobbit",
        "author": "J.R.R. Tolkien",
        "genre": "Fantasy",
        "description": "A homebody hobbit is swept into an epic quest to reclaim a stolen treasure guarded by a dragon.",
        "isbn": "978-0547928227",
    },
    {
        "title": "A Game of Thrones",
        "author": "George R.R. Martin",
        "genre": "Fantasy",
        "description": "Noble families wage war for control of the Iron Throne while an ancient enemy stirs in the north.",
        "isbn": "978-0553593716",
    },
    {
        "title": "The Name of the Wind",
        "author": "Patrick Rothfuss",
        "genre": "Fantasy",
        "description": "A legendary figure recounts his journey from gifted child to the most notorious wizard alive.",
        "isbn": "978-0756404741",
    },
    {
        "title": "Mistborn: The Final Empire",
        "author": "Brandon Sanderson",
        "genre": "Fantasy",
        "description": "A street urchin discovers she has powers that could overthrow a seemingly immortal ruler.",
        "isbn": "978-0765311788",
    },
    # --- Mystery / Thriller ---
    {
        "title": "Gone Girl",
        "author": "Gillian Flynn",
        "genre": "Mystery",
        "description": "A woman disappears on her wedding anniversary, and suspicion falls on her husband.",
        "isbn": "978-0307588371",
    },
    {
        "title": "The Girl with the Dragon Tattoo",
        "author": "Stieg Larsson",
        "genre": "Mystery",
        "description": "A journalist and a young hacker investigate a decades-old disappearance in a wealthy Swedish family.",
        "isbn": "978-0307454546",
    },
    {
        "title": "And Then There Were None",
        "author": "Agatha Christie",
        "genre": "Mystery",
        "description": "Ten strangers are lured to an island where they begin to die one by one.",
        "isbn": "978-0062073488",
    },
    {
        "title": "The Da Vinci Code",
        "author": "Dan Brown",
        "genre": "Thriller",
        "description": "A symbologist uncovers a trail of clues hidden in the works of Leonardo da Vinci.",
        "isbn": "978-0307474278",
    },
    {
        "title": "The Silent Patient",
        "author": "Alex Michaelides",
        "genre": "Thriller",
        "description": "A woman shoots her husband and then never speaks again; a therapist becomes obsessed with uncovering why.",
        "isbn": "978-1250301697",
    },
    # --- Romance ---
    {
        "title": "Pride and Prejudice",
        "author": "Jane Austen",
        "genre": "Romance",
        "description": "Elizabeth Bennet navigates manners, morality, and marriage in Regency-era England.",
        "isbn": "978-0141439518",
    },
    {
        "title": "The Notebook",
        "author": "Nicholas Sparks",
        "genre": "Romance",
        "description": "An elderly man reads a love story to a woman suffering from dementia — it is their own.",
        "isbn": "978-1455582877",
    },
    {
        "title": "Outlander",
        "author": "Diana Gabaldon",
        "genre": "Romance",
        "description": "A WWII nurse is transported back to 18th-century Scotland where she falls for a Highland warrior.",
        "isbn": "978-0440212560",
    },
    {
        "title": "Beach Read",
        "author": "Emily Henry",
        "genre": "Romance",
        "description": "Two writers with opposite styles swap genres for the summer and discover unexpected feelings.",
        "isbn": "978-1984806734",
    },
    # --- Horror ---
    {
        "title": "The Shining",
        "author": "Stephen King",
        "genre": "Horror",
        "description": "A family moves to an isolated hotel for the winter where a sinister presence influences the father.",
        "isbn": "978-0307743657",
    },
    {
        "title": "Frankenstein",
        "author": "Mary Shelley",
        "genre": "Horror",
        "description": "A scientist creates a sapient creature, only to be horrified by what he has brought to life.",
        "isbn": "978-0141439471",
    },
    {
        "title": "Mexican Gothic",
        "author": "Silvia Moreno-Garcia",
        "genre": "Horror",
        "description": "A glamorous socialite investigates her cousin's mysterious illness at a decaying English mansion in 1950s Mexico.",
        "isbn": "978-0525620785",
    },
    # --- Historical Fiction ---
    {
        "title": "All the Light We Cannot See",
        "author": "Anthony Doerr",
        "genre": "Historical Fiction",
        "description": "The paths of a blind French girl and a German soldier converge during WWII.",
        "isbn": "978-1501173219",
    },
    {
        "title": "The Book Thief",
        "author": "Markus Zusak",
        "genre": "Historical Fiction",
        "description": "Narrated by Death, a girl in Nazi Germany finds solace by stealing books and sharing them.",
        "isbn": "978-0375842207",
    },
    {
        "title": "Pachinko",
        "author": "Min Jin Lee",
        "genre": "Historical Fiction",
        "description": "Four generations of a Korean family in Japan grapple with identity, discrimination, and resilience.",
        "isbn": "978-1455563937",
    },
    # --- Non-Fiction ---
    {
        "title": "Sapiens: A Brief History of Humankind",
        "author": "Yuval Noah Harari",
        "genre": "Non-Fiction",
        "description": "An exploration of how Homo sapiens came to dominate the planet through cognitive, agricultural, and scientific revolutions.",
        "isbn": "978-0062316097",
    },
    {
        "title": "Educated",
        "author": "Tara Westover",
        "genre": "Non-Fiction",
        "description": "A woman raised in a survivalist family in Idaho escapes to earn a PhD from Cambridge.",
        "isbn": "978-0399590504",
    },
    {
        "title": "Becoming",
        "author": "Michelle Obama",
        "genre": "Non-Fiction",
        "description": "The former First Lady shares the experiences that shaped her — from Chicago to the White House.",
        "isbn": "978-1524763138",
    },
    # --- Biography ---
    {
        "title": "Steve Jobs",
        "author": "Walter Isaacson",
        "genre": "Biography",
        "description": "The authorized biography of Apple's co-founder, drawn from over forty interviews with Jobs himself.",
        "isbn": "978-1451648539",
    },
    {
        "title": "The Diary of a Young Girl",
        "author": "Anne Frank",
        "genre": "Biography",
        "description": "A Jewish teenager's diary written while hiding from the Nazis in occupied Amsterdam.",
        "isbn": "978-0553296983",
    },
    # --- Self-Help ---
    {
        "title": "Atomic Habits",
        "author": "James Clear",
        "genre": "Self-Help",
        "description": "A practical guide to building good habits and breaking bad ones through tiny changes.",
        "isbn": "978-0735211292",
    },
    {
        "title": "The 7 Habits of Highly Effective People",
        "author": "Stephen R. Covey",
        "genre": "Self-Help",
        "description": "A principle-centered approach for solving personal and professional problems.",
        "isbn": "978-1982137274",
    },
    # --- Poetry ---
    {
        "title": "Milk and Honey",
        "author": "Rupi Kaur",
        "genre": "Poetry",
        "description": "A collection of poetry about survival, love, loss, and femininity.",
        "isbn": "978-1449474256",
    },
    {
        "title": "The Sun and Her Flowers",
        "author": "Rupi Kaur",
        "genre": "Poetry",
        "description": "Poems about wilting, falling, rooting, growing, and blooming.",
        "isbn": "978-1449486792",
    },
    # --- Graphic Novel ---
    {
        "title": "Maus",
        "author": "Art Spiegelman",
        "genre": "Graphic Novel",
        "description": "A graphic novel depicting the author's father's experiences as a Holocaust survivor, with Jews drawn as mice.",
        "isbn": "978-0394747231",
    },
    {
        "title": "Persepolis",
        "author": "Marjane Satrapi",
        "genre": "Graphic Novel",
        "description": "A memoir of growing up in Iran during and after the Islamic Revolution.",
        "isbn": "978-0375714573",
    },
    # --- Young Adult ---
    {
        "title": "The Hunger Games",
        "author": "Suzanne Collins",
        "genre": "Young Adult",
        "description": "In a dystopian future, teenagers are forced to fight to the death in a televised spectacle.",
        "isbn": "978-0439023481",
    },
    {
        "title": "The Fault in Our Stars",
        "author": "John Green",
        "genre": "Young Adult",
        "description": "Two teens with cancer fall in love and travel to Amsterdam to meet their favourite author.",
        "isbn": "978-0142424179",
    },
    {
        "title": "Percy Jackson & the Lightning Thief",
        "author": "Rick Riordan",
        "genre": "Young Adult",
        "description": "A twelve-year-old discovers he is the son of Poseidon and must prevent a war among the gods.",
        "isbn": "978-0786838653",
    },
    # --- Philosophy ---
    {
        "title": "Meditations",
        "author": "Marcus Aurelius",
        "genre": "Philosophy",
        "description": "Personal writings of the Roman Emperor on Stoic philosophy and self-improvement.",
        "isbn": "978-0140449334",
    },
    {
        "title": "The Republic",
        "author": "Plato",
        "genre": "Philosophy",
        "description": "Socratic dialogues exploring justice, the ideal state, and the philosopher-king.",
        "isbn": "978-0140455113",
    },
    # --- Science ---
    {
        "title": "A Brief History of Time",
        "author": "Stephen Hawking",
        "genre": "Science",
        "description": "An accessible exploration of cosmology, black holes, and the nature of time.",
        "isbn": "978-0553380163",
    },
    {
        "title": "The Gene: An Intimate History",
        "author": "Siddhartha Mukherjee",
        "genre": "Science",
        "description": "The story of the gene and the science of heredity from Mendel to CRISPR.",
        "isbn": "978-1476733524",
    },
    # --- Classics ---
    {
        "title": "1984",
        "author": "George Orwell",
        "genre": "Classics",
        "description": "In a totalitarian society, a man begins to question the oppressive regime and its omnipresent surveillance.",
        "isbn": "978-0451524935",
    },
    {
        "title": "Brave New World",
        "author": "Aldous Huxley",
        "genre": "Classics",
        "description": "A futuristic society achieves harmony through genetic engineering and conditioning, but at the cost of freedom.",
        "isbn": "978-0060850524",
    },
    {
        "title": "Crime and Punishment",
        "author": "Fyodor Dostoevsky",
        "genre": "Classics",
        "description": "A poor student in St. Petersburg commits murder and struggles with guilt and redemption.",
        "isbn": "978-0486415871",
    },
]


def seed_books(db: Session):
    """Insert mock books if the table is empty."""
    if db.query(Book).count() > 0:
        return

    random.seed(42)
    for data in BOOKS:
        copies = random.randint(1, 8)
        book = Book(
            title=data["title"],
            author=data["author"],
            genre=data["genre"],
            description=data["description"],
            isbn=data["isbn"],
            copies_available=copies,
            total_copies=copies,
        )
        db.add(book)
    db.commit()
