import os
import json
import hmac
import hashlib
import sqlite3
import time
from urllib.parse import parse_qsl
from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

DB_PATH = os.getenv("DB_PATH", "market.db")
BOT_TOKEN = os.getenv("BOT_TOKEN", "")

app = FastAPI(title="Taxi Toshkent Market API", version="0.1.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Restrict to your Mini App domain before production.
    allow_credentials=False,
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type", "X-Telegram-Init-Data"],
)

def connect():
    db = sqlite3.connect(DB_PATH)
    db.row_factory = sqlite3.Row
    return db

def init_db():
    with connect() as db:
        db.execute("""CREATE TABLE IF NOT EXISTS users (
            telegram_id INTEGER PRIMARY KEY,
            display_name TEXT NOT NULL,
            username TEXT,
            created_at INTEGER NOT NULL
        )""")
        db.execute("""CREATE TABLE IF NOT EXISTS listings (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            seller_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            price INTEGER NOT NULL,
            cars_json TEXT NOT NULL,
            details TEXT NOT NULL DEFAULT '',
            created_at INTEGER NOT NULL,
            status TEXT NOT NULL DEFAULT 'active',
            FOREIGN KEY(seller_id) REFERENCES users(telegram_id)
        )""")

@app.on_event("startup")
def startup():
    init_db()

def verify_init_data(raw: str):
    if not BOT_TOKEN:
        raise HTTPException(503, "Server sozlamasida BOT_TOKEN yo‘q.")
    pairs = dict(parse_qsl(raw, keep_blank_values=True))
    received_hash = pairs.pop("hash", None)
    if not received_hash:
        raise HTTPException(401, "Telegram tasdiqlash ma’lumoti topilmadi.")
    check = "\n".join(f"{k}={v}" for k, v in sorted(pairs.items()))
    secret = hmac.new(b"WebAppData", BOT_TOKEN.encode(), hashlib.sha256).digest()
    expected = hmac.new(secret, check.encode(), hashlib.sha256).hexdigest()
    if not hmac.compare_digest(expected, received_hash):
        raise HTTPException(401, "Telegram tasdiqlashi noto‘g‘ri.")
    auth_date = int(pairs.get("auth_date", "0"))
    if not auth_date or abs(int(time.time()) - auth_date) > 86400:
        raise HTTPException(401, "Telegram sessiyasi eskirgan.")
    try:
        user = json.loads(pairs["user"])
    except Exception:
        raise HTTPException(401, "Telegram foydalanuvchisi o‘qilmadi.")
    return user

def current_user(init_data: str):
    user = verify_init_data(init_data)
    uid = int(user["id"])
    name = (user.get("first_name", "") + " " + user.get("last_name", "")).strip() or "Foydalanuvchi"
    username = user.get("username")
    with connect() as db:
        db.execute(
            "INSERT INTO users(telegram_id,display_name,username,created_at) VALUES(?,?,?,?) "
            "ON CONFLICT(telegram_id) DO UPDATE SET display_name=excluded.display_name, username=excluded.username",
            (uid, name[:80], username, int(time.time()))
        )
    return {"id": uid, "name": name[:80]}

class ListingInput(BaseModel):
    title: str = Field(min_length=4, max_length=70)
    price: int = Field(ge=1000, le=100000000)
    cars: list[str] = Field(min_length=1, max_length=30)
    details: str = Field(default="", max_length=1200)

@app.get("/health")
def health():
    return {"ok": True, "service": "taxi-toshkent-market-api"}

@app.get("/listings")
def get_listings():
    with connect() as db:
        rows = db.execute(
            "SELECT l.id,l.title,l.price,l.cars_json,l.details,l.created_at,u.display_name "
            "FROM listings l JOIN users u ON u.telegram_id=l.seller_id "
            "WHERE l.status='active' ORDER BY l.created_at DESC LIMIT 200"
        ).fetchall()
    return [{
        "id": r["id"], "title": r["title"], "price": r["price"],
        "cars": json.loads(r["cars_json"]), "details": r["details"],
        "created_at": r["created_at"], "seller_name": r["display_name"]
    } for r in rows]

@app.get("/me/listings")
def my_listings(x_telegram_init_data: str = Header(default="")):
    if not x_telegram_init_data:
        raise HTTPException(401, "Telegram orqali kirish talab qilinadi.")
    user = current_user(x_telegram_init_data)
    with connect() as db:
        rows = db.execute(
            "SELECT id,title,price,cars_json,details,created_at FROM listings "
            "WHERE seller_id=? ORDER BY created_at DESC LIMIT 100",
            (user["id"],)
        ).fetchall()
    return [{
        "id": r["id"], "title": r["title"], "price": r["price"],
        "cars": json.loads(r["cars_json"]), "details": r["details"],
        "created_at": r["created_at"], "seller_name": user["name"]
    } for r in rows]

@app.post("/listings")
def create_listing(data: ListingInput, x_telegram_init_data: str = Header(default="")):
    if not x_telegram_init_data:
        raise HTTPException(401, "Telegram orqali kirish talab qilinadi.")
    user = current_user(x_telegram_init_data)
    cars = [c.strip()[:60] for c in data.cars if c.strip()]
    if not cars:
        raise HTTPException(422, "Kamida bitta mashina nomini kiriting.")
    with connect() as db:
        cur = db.execute(
            "INSERT INTO listings(seller_id,title,price,cars_json,details,created_at) VALUES(?,?,?,?,?,?)",
            (user["id"], data.title.strip(), data.price, json.dumps(cars, ensure_ascii=False),
             data.details.strip(), int(time.time()))
        )
        listing_id = cur.lastrowid
    return {"ok": True, "id": listing_id, "message": "E’lon saqlandi."}

# No password collection, account credentials, escrow, payment, or commission logic.
# Account transfers and resale may be restricted by the game publisher's rules.
