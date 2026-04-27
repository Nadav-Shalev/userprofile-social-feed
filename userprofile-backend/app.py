import os
import re
from dotenv import load_dotenv
from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS
import requests
import mysql.connector
from mock_data import MOCK_USERS, MOCK_POSTS

load_dotenv()

FRONTEND_DIR = os.path.join(os.path.dirname(__file__), '..', 'userprofile-frontend')

app = Flask(__name__, static_folder=FRONTEND_DIR, static_url_path='/static')
CORS(app)

# ─── Config ───────────────────────────────────────────────────────────────────
DEFAULT_USER_ID = 1
BASE_URL = "https://jsonplaceholder.typicode.com"
DICEBEAR_URL = "https://api.dicebear.com/7.x/avataaars/svg"

def get_db_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME")
    )

def is_db_available():
    try:
        conn = get_db_connection()
        conn.close()
        return True
    except Exception:
        return False

# ─── Mock helpers (mirror the JSON shape of each real DB route) ───────────────

def _mock_feed_shape(post):
    user = next((u for u in MOCK_USERS if u["id"] == post["author_id"]), None)
    if user is None:
        return None
    return {
        "id":         post["id"],
        "author_id":  post["author_id"],
        "title":      post["title"],
        "body":       post["body"],
        "author":     user["username"],
        "avatar":     user["avatar"],
        "created_at": post["created_at"],
        "tags":       list(post["tags"]),
    }

def mock_get_all_posts(limit=10, offset=0):
    result = [r for r in (_mock_feed_shape(p) for p in MOCK_POSTS) if r]
    result.sort(key=lambda p: p["created_at"], reverse=True)
    return result[offset:offset + limit]

def mock_get_user(user_id):
    user = next((u for u in MOCK_USERS if u["id"] == user_id), None)
    if user is None:
        return None
    return {"name": user["name"], "username": user["username"],
            "email": user["email"], "bio": user["bio"], "avatar": user["avatar"]}

def mock_get_user_posts(user_id, limit=10, offset=0):
    posts = [
        {"id": p["id"], "title": p["title"], "body": p["body"],
         "created_at": p["created_at"], "tags": list(p["tags"])}
        for p in MOCK_POSTS if p["author_id"] == user_id
    ]
    posts.sort(key=lambda p: p["created_at"], reverse=True)
    return posts[offset:offset + limit]

def mock_search_users(q, limit=10, offset=0):
    q_lower = q.lower()
    results = [
        {"id": u["id"], "name": u["name"], "username": u["username"],
         "email": u["email"], "avatar": u["avatar"]}
        for u in MOCK_USERS
        if q_lower in u["name"].lower()
        or q_lower in u["username"].lower()
        or q_lower in u["email"].lower()
    ]
    return results[offset:offset + limit]

def mock_get_posts_by_tag(tag_name, limit=10, offset=0):
    result = [
        r for r in (
            _mock_feed_shape(p) for p in MOCK_POSTS
            if tag_name in [t.lower() for t in p["tags"]]
        ) if r
    ]
    result.sort(key=lambda p: p["created_at"], reverse=True)
    return result[offset:offset + limit]

# ─── Debug User (Pikachu) ────────────────────────────────────────────────────
PIKACHU_USER = {
    "name": "Pikachu",
    "username": "picka1234",
    "email": "pickapicka@example.com",
    "bio": "Pika pika! Shocking the world one thunderbolt at a time.",
    "avatar": "https://images-wixmp-ed30a86b8c4ca887773594c2.wixmp.com/f/fe58bbba-fabe-4ca9-a574-04bb6f4d453d/d4j47k3-8983fc90-50e8-47ee-a08c-e7a31e7401ab.jpg/v1/fit/w_466,h_466,q_70,strp/pikachu_profile_picture_by_ssjlinkoot_d4j47k3-375w-2x.jpg?token=eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9.eyJzdWIiOiJ1cm46YXBwOjdlMGQxODg5ODIyNjQzNzNhNWYwZDQxNWVhMGQyNmUwIiwiaXNzIjoidXJuOmFwcDo3ZTBkMTg4OTgyMjY0MzczYTVmMGQ0MTVlYTBkMjZlMCIsIm9iaiI6W1t7ImhlaWdodCI6Ijw9NDY2IiwicGF0aCI6Ii9mL2ZlNThiYmJhLWZhYmUtNGNhOS1hNTc0LTA0YmI2ZjRkNDUzZC9kNGo0N2szLTg5ODNmYzkwLTUwZTgtNDdlZS1hMDhjLWU3YTMxZTc0MDFhYi5qcGciLCJ3aWR0aCI6Ijw9NDY2In1dXSwiYXVkIjpbInVybjpzZXJ2aWNlOmltYWdlLm9wZXJhdGlvbnMiXX0.4Wis4IJM9ZFTO3ZrpYl-ZFNg3yjhVkZO8JiozP4NKI0"
}

PIKACHU_POSTS = [
    {"title": "Just learned Thunderbolt!", "body": "Pika pika! Today Ash taught me a new move. I can now zap anything within 100 meters. Watch out Team Rocket!"},
    {"title": "Ketchup is the best food", "body": "I don't care what anyone says. Ketchup bottles are the greatest invention of all time. Pika!"}
]
# ──────────────────────────────────────────────────────────────────────────────

def get_user_from_db(user_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()
    return user

def fetch_user(user_id):
    response = requests.get(f"{BASE_URL}/users/{user_id}")
    return response.json()

def get_posts_from_db(user_id):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT title, body FROM posts WHERE author_id = %s", (user_id,))
    posts = cursor.fetchall()
    cursor.close()
    conn.close()
    return posts

def get_user_posts_with_tags(user_id, limit=10, offset=0):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT p.id, p.title, p.body, p.created_at,
               tags.name AS tag_name
        FROM (
            SELECT id, title, body, created_at
            FROM posts
            WHERE author_id = %s
            ORDER BY created_at DESC, id DESC
            LIMIT %s OFFSET %s
        ) AS p
        LEFT JOIN posts_tags ON p.id = posts_tags.post_id
        LEFT JOIN tags ON posts_tags.tag_id = tags.id
        ORDER BY p.created_at DESC, p.id DESC
    """, (user_id, limit, offset))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()

    posts = {}
    for row in rows:
        pid = row["id"]
        if pid not in posts:
            posts[pid] = {
                "id": pid,
                "title": row["title"],
                "body": row["body"],
                "created_at": str(row["created_at"]),
                "tags": []
            }
        if row["tag_name"]:
            posts[pid]["tags"].append(row["tag_name"])
    return list(posts.values())

def fetch_posts(user_id):
    response = requests.get(f"{BASE_URL}/posts", params={"userId": user_id})
    return response.json()

@app.route('/')
def index():
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/tag/<path:tag_name>')
def tag_page(tag_name):
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/user/<int:user_id>')
def user_page(user_id):
    return send_from_directory(FRONTEND_DIR, 'index.html')

@app.route('/user/<path:filename>')
def user_static(filename):
    return send_from_directory(FRONTEND_DIR, filename)

@app.route('/api/user/<int:user_id>')
def get_user(user_id):
    if user_id == 999:
        return jsonify(PIKACHU_USER)
    try:
        user = get_user_from_db(user_id)
        if user is None:
            return jsonify({"error": "User not found"}), 404

        avatar = user.get("avatar")
        if not avatar:
            avatar = f"{DICEBEAR_URL}?seed={user.get('username')}"
            conn = get_db_connection()
            cursor = conn.cursor()
            cursor.execute("UPDATE users SET avatar = %s WHERE id = %s", (avatar, user_id))
            conn.commit()
            cursor.close()
            conn.close()

        return jsonify({
            "name": user.get("name"),
            "username": user.get("username"),
            "email": user.get("email"),
            "bio": user.get("bio", ""),
            "avatar": avatar
        })
    except Exception:
        user = mock_get_user(user_id)
        if user is None:
            return jsonify({"error": "User not found"}), 404
        return jsonify(user)

@app.route('/api/posts/<int:user_id>')
def get_posts(user_id):
    if user_id == 999:
        return jsonify(PIKACHU_POSTS)
    limit  = request.args.get("limit",  10, type=int)
    offset = request.args.get("offset",  0, type=int)
    try:
        posts = get_user_posts_with_tags(user_id, limit, offset)
        return jsonify(posts)
    except Exception:
        return jsonify(mock_get_user_posts(user_id, limit, offset))

@app.route('/api/posts', methods=['GET'])
def get_all_posts():
    limit  = request.args.get("limit",  10, type=int)
    offset = request.args.get("offset",  0, type=int)

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT p.id, p.author_id, p.title, p.body, p.created_at,
                   users.username, users.avatar, tags.name AS tag_name
            FROM (
                SELECT id, author_id, title, body, created_at
                FROM posts
                ORDER BY created_at DESC, id DESC
                LIMIT %s OFFSET %s
            ) AS p
            JOIN users ON p.author_id = users.id
            LEFT JOIN posts_tags ON p.id = posts_tags.post_id
            LEFT JOIN tags ON posts_tags.tag_id = tags.id
            ORDER BY p.created_at DESC, p.id DESC
        """, (limit, offset))
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        posts = {}
        for row in rows:
            pid = row["id"]
            if pid not in posts:
                posts[pid] = {
                    "id": pid,
                    "author_id": row["author_id"],
                    "title": row["title"],
                    "body": row["body"],
                    "author": row["username"],
                    "avatar": row["avatar"],
                    "created_at": str(row["created_at"]),
                    "tags": []
                }
            if row["tag_name"]:
                posts[pid]["tags"].append(row["tag_name"])

        return jsonify(list(posts.values()))
    except Exception:
        return jsonify(mock_get_all_posts(limit, offset))

@app.route('/api/posts', methods=['POST'])
def create_post():
    if not is_db_available():
        return jsonify({"error": "Database is unavailable. Write actions are disabled in mock mode."}), 503
    data = request.get_json()
    email = data.get("email") if data else None
    title = data.get("title") if data else None
    body  = data.get("body")  if data else None
    tags  = data.get("tags")  if data else None

    email = email.strip() if email else email
    title = title.strip() if title else title
    body  = body.strip()  if body  else body

    if not email or not title or not body:
        return jsonify({"error": "Missing required fields"}), 400

    if title and len(title) > 150:
        return jsonify({"error": "Title must be 150 characters or fewer"}), 400

    if body and len(body) > 5000:
        return jsonify({"error": "Body must be 5000 characters or fewer"}), 400

    if tags is not None and isinstance(tags, list) and len(tags) > 10:
        return jsonify({"error": "You can add at most 10 tags"}), 400

    if tags is not None and not isinstance(tags, list):
        return jsonify({"error": "Tags must be a list"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
    user = cursor.fetchone()
    if user is None:
        cursor.close()
        conn.close()
        return jsonify({"error": "User not found"}), 404

    cursor.execute(
        "INSERT INTO posts (author_id, title, body) VALUES (%s, %s, %s)",
        (user[0], title, body)
    )
    post_id = cursor.lastrowid

    if tags:
        for tag in tags:
            tag = tag.strip().lower()
            if not tag:
                continue
            cursor.execute("INSERT IGNORE INTO tags (name) VALUES (%s)", (tag,))
            cursor.execute("SELECT id FROM tags WHERE name = %s", (tag,))
            tag_id = cursor.fetchone()[0]
            cursor.execute(
                "INSERT IGNORE INTO posts_tags (post_id, tag_id) VALUES (%s, %s)",
                (post_id, tag_id)
            )

    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"message": "Post created successfully", "post_id": post_id}), 201

@app.route('/api/users/search')
def search_users():
    q      = request.args.get('q')
    limit  = request.args.get('limit',  10, type=int)
    offset = request.args.get('offset',  0, type=int)
    if not q:
        return jsonify({"error": "Missing query"}), 400

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        like = '%' + q + '%'
        cursor.execute(
            "SELECT id, name, username, email, avatar FROM users"
            " WHERE name LIKE %s OR username LIKE %s OR email LIKE %s"
            " LIMIT %s OFFSET %s",
            (like, like, like, limit, offset)
        )
        results = cursor.fetchall()
        cursor.close()
        conn.close()
        return jsonify(results)
    except Exception:
        return jsonify(mock_search_users(q, limit, offset))

@app.route('/api/feed')
def get_feed():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT posts.title, posts.body, users.username, users.avatar
        FROM posts
        JOIN users ON posts.author_id = users.id
    """)
    feed = cursor.fetchall()
    cursor.close()
    conn.close()
    return jsonify(feed)

@app.route('/api/tags/<tag_name>/posts')
def get_posts_by_tag(tag_name):
    tag_name = tag_name.strip().lower()
    limit  = request.args.get("limit",  10, type=int)
    offset = request.args.get("offset",  0, type=int)

    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT p.id, p.author_id, p.title, p.body, p.created_at,
                   users.username, users.avatar, tags.name AS tag_name
            FROM (
                SELECT id, author_id, title, body, created_at
                FROM posts
                WHERE id IN (
                    SELECT pt.post_id FROM posts_tags pt
                    JOIN tags t ON pt.tag_id = t.id
                    WHERE t.name = %s
                )
                ORDER BY created_at DESC, id DESC
                LIMIT %s OFFSET %s
            ) AS p
            JOIN users ON p.author_id = users.id
            LEFT JOIN posts_tags ON p.id = posts_tags.post_id
            LEFT JOIN tags ON posts_tags.tag_id = tags.id
            ORDER BY p.created_at DESC, p.id DESC
        """, (tag_name, limit, offset))
        rows = cursor.fetchall()
        cursor.close()
        conn.close()

        posts = {}
        for row in rows:
            pid = row["id"]
            if pid not in posts:
                posts[pid] = {
                    "id": pid,
                    "author_id": row["author_id"],
                    "title": row["title"],
                    "body": row["body"],
                    "author": row["username"],
                    "avatar": row["avatar"],
                    "created_at": str(row["created_at"]),
                    "tags": []
                }
            if row["tag_name"]:
                posts[pid]["tags"].append(row["tag_name"])

        return jsonify(list(posts.values()))
    except Exception:
        return jsonify(mock_get_posts_by_tag(tag_name, limit, offset))

@app.route('/api/users', methods=['POST'])
def create_user():
    if not is_db_available():
        return jsonify({"error": "Database is unavailable. Write actions are disabled in mock mode."}), 503
    data     = request.get_json()
    name     = data.get("name")     if data else None
    username = data.get("username") if data else None
    email    = data.get("email")    if data else None
    bio      = data.get("bio", "")  if data else ""

    name     = name.strip()     if name     else name
    username = username.strip() if username else username
    email    = email.strip()    if email    else email
    bio      = bio.strip()      if bio      else ""

    if not name or not username or not email:
        return jsonify({"error": "Name, username, and email are required"}), 400

    if len(name) > 100:
        return jsonify({"error": "Name must be 100 characters or fewer"}), 400

    if len(username) > 50:
        return jsonify({"error": "Username must be 50 characters or fewer"}), 400

    if len(email) > 100:
        return jsonify({"error": "Email must be 100 characters or fewer"}), 400

    if len(bio) > 300:
        return jsonify({"error": "Bio must be 300 characters or fewer"}), 400

    if not re.match(r'^[a-zA-Z0-9_.]+$', username):
        return jsonify({"error": "Username can only contain letters, numbers, underscores, and dots"}), 400

    if "@" not in email or "." not in email:
        return jsonify({"error": "Invalid email format"}), 400

    conn = get_db_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT id FROM users WHERE username = %s", (username,))
    if cursor.fetchone():
        cursor.close()
        conn.close()
        return jsonify({"error": "Username already taken"}), 400

    cursor.execute("SELECT id FROM users WHERE email = %s", (email,))
    if cursor.fetchone():
        cursor.close()
        conn.close()
        return jsonify({"error": "Email already registered"}), 400

    avatar = f"{DICEBEAR_URL}?seed={username}"

    cursor.execute(
        "INSERT INTO users (name, username, email, bio, avatar) VALUES (%s, %s, %s, %s, %s)",
        (name, username, email, bio, avatar)
    )
    user_id = cursor.lastrowid
    conn.commit()
    cursor.close()
    conn.close()

    return jsonify({"message": "User registered successfully", "user_id": user_id}), 201

@app.route('/api/test-db')
def test_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("SELECT 1")
    result = cursor.fetchone()
    cursor.close()
    conn.close()
    return jsonify({"result": list(result)})

if __name__ == '__main__':
    app.run(debug=True)