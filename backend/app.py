from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
import sqlite3
import os

from database import init_database


# ============================================================
# APP SETUP
# ============================================================

app = Flask(__name__)
CORS(app)

DATABASE = os.path.join(
    os.path.dirname(os.path.abspath(__file__)),
    "standards.db"
)


# ============================================================
# DATABASE CONNECTION
# ============================================================

def get_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


# ============================================================
# HOME
# ============================================================

@app.route("/", methods=["GET"])
def home():
    return jsonify({
        "success": True,
        "message": "SIH Indian Standards Recommendation Backend is running!",
        "version": "1.0"
    })


# ============================================================
# HEALTH CHECK
# ============================================================

@app.route("/api/health", methods=["GET"])
def health():
    return jsonify({
        "success": True,
        "status": "healthy",
        "service": "SIH Standards Recommendation API"
    })


# ============================================================
# GET ALL STANDARDS
# ============================================================

@app.route("/api/standards", methods=["GET"])
def get_standards():

    conn = get_db()

    standards = conn.execute("""
        SELECT *
        FROM standards
        ORDER BY standard_number
    """).fetchall()

    conn.close()

    return jsonify({
        "success": True,
        "count": len(standards),
        "standards": [dict(row) for row in standards]
    })


# ============================================================
# SEARCH STANDARDS
# ============================================================

@app.route("/api/standards/search", methods=["GET"])
def search_standards():

    query = request.args.get("q", "").strip()

    if not query:
        return jsonify({
            "success": False,
            "message": "Please provide a search query."
        }), 400

    search_text = f"%{query}%"

    conn = get_db()

    standards = conn.execute("""
        SELECT *
        FROM standards
        WHERE standard_number LIKE ?
           OR title LIKE ?
           OR description LIKE ?
           OR scope LIKE ?
           OR category LIKE ?
           OR keywords LIKE ?
           OR status LIKE ?
        ORDER BY standard_number
    """, (
        search_text,
        search_text,
        search_text,
        search_text,
        search_text,
        search_text,
        search_text
    )).fetchall()

    conn.close()

    return jsonify({
        "success": True,
        "query": query,
        "count": len(standards),
        "results": [dict(row) for row in standards]
    })


# ============================================================
# GET SINGLE STANDARD
# ============================================================

@app.route("/api/standards/<int:standard_id>", methods=["GET"])
def get_standard(standard_id):

    conn = get_db()

    standard = conn.execute("""
        SELECT *
        FROM standards
        WHERE id = ?
    """, (standard_id,)).fetchone()

    conn.close()

    if standard is None:
        return jsonify({
            "success": False,
            "message": "Standard not found."
        }), 404

    return jsonify({
        "success": True,
        "standard": dict(standard)
    })


# ============================================================
# RECOMMEND STANDARDS
# ============================================================

@app.route("/api/recommend", methods=["POST"])
def recommend():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "success": False,
            "message": "Please provide JSON data."
        }), 400

    requirement = str(data.get("requirement", "")).strip()

    if not requirement:
        return jsonify({
            "success": False,
            "message": "Procurement requirement cannot be empty."
        }), 400

    conn = get_db()

    standards = conn.execute("""
        SELECT *
        FROM standards
    """).fetchall()

    conn.close()

    # Convert requirement into words
    requirement_words = set(
        requirement.lower()
        .replace(",", " ")
        .replace(".", " ")
        .replace("(", " ")
        .replace(")", " ")
        .replace("/", " ")
        .replace("-", " ")
        .split()
    )

    recommendations = []

    for standard in standards:

        keywords = set(
            (standard["keywords"] or "")
            .lower()
            .replace(",", " ")
            .replace("/", " ")
            .replace("-", " ")
            .split()
        )

        title_words = set(
            (standard["title"] or "")
            .lower()
            .replace(",", " ")
            .replace("/", " ")
            .replace("-", " ")
            .split()
        )

        description_words = set(
            (standard["description"] or "")
            .lower()
            .replace(",", " ")
            .replace("/", " ")
            .replace("-", " ")
            .split()
        )

        scope_words = set(
            (standard["scope"] or "")
            .lower()
            .replace(",", " ")
            .replace("/", " ")
            .replace("-", " ")
            .split()
        )

        category_words = set(
            (standard["category"] or "")
            .lower()
            .replace(",", " ")
            .replace("/", " ")
            .replace("-", " ")
            .split()
        )

        searchable_words = (
            keywords
            | title_words
            | description_words
            | scope_words
            | category_words
        )

        matched_words = requirement_words.intersection(
            searchable_words
        )

        score = len(matched_words)

        if score > 0:

            match_score = min(
                95,
                50 + (score * 10)
            )

            recommendations.append({
                "standard_id": standard["id"],
                "standard_number": standard["standard_number"],
                "title": standard["title"],
                "description": standard["description"],
                "scope": standard["scope"],
                "category": standard["category"],
                "keywords": standard["keywords"],
                "status": standard["status"],
                "year": standard["year"],
                "related_standards": standard["related_standards"],
                "match_score": match_score,
                "matched_terms": sorted(list(matched_words)),
                "reason": (
                    "This standard matches terms found "
                    "in the procurement requirement."
                )
            })

    recommendations.sort(
        key=lambda item: item["match_score"],
        reverse=True
    )

    recommendations = recommendations[:5]

    return jsonify({
        "success": True,
        "requirement": requirement,
        "count": len(recommendations),
        "recommendations": recommendations
    })


# ============================================================
# SIGNUP
# ============================================================

@app.route("/api/auth/signup", methods=["POST"])
def signup():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "success": False,
            "message": "Please provide JSON data."
        }), 400

    name = str(data.get("name", "")).strip()
    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    if not name or not email or not password:
        return jsonify({
            "success": False,
            "message": "Name, email and password are required."
        }), 400

    if len(password) < 6:
        return jsonify({
            "success": False,
            "message": "Password must be at least 6 characters."
        }), 400

    conn = get_db()

    existing_user = conn.execute("""
        SELECT id
        FROM users
        WHERE email = ?
    """, (email,)).fetchone()

    if existing_user:
        conn.close()

        return jsonify({
            "success": False,
            "message": "Email already registered."
        }), 409

    password_hash = generate_password_hash(password)

    cursor = conn.execute("""
        INSERT INTO users
        (name, email, password_hash)
        VALUES (?, ?, ?)
    """, (
        name,
        email,
        password_hash
    ))

    user_id = cursor.lastrowid

    conn.commit()
    conn.close()

    return jsonify({
        "success": True,
        "message": "Account created successfully.",
        "user": {
            "id": user_id,
            "name": name,
            "email": email
        }
    }), 201


# ============================================================
# LOGIN
# ============================================================

@app.route("/api/auth/login", methods=["POST"])
def login():

    data = request.get_json(silent=True)

    if not data:
        return jsonify({
            "success": False,
            "message": "Please provide JSON data."
        }), 400

    email = str(data.get("email", "")).strip().lower()
    password = str(data.get("password", ""))

    if not email or not password:
        return jsonify({
            "success": False,
            "message": "Email and password are required."
        }), 400

    conn = get_db()

    user = conn.execute("""
        SELECT id, name, email, password_hash
        FROM users
        WHERE email = ?
    """, (email,)).fetchone()

    conn.close()

    if user is None:
        return jsonify({
            "success": False,
            "message": "Invalid email or password."
        }), 401

    if not check_password_hash(
        user["password_hash"],
        password
    ):
        return jsonify({
            "success": False,
            "message": "Invalid email or password."
        }), 401

    return jsonify({
        "success": True,
        "message": "Login successful.",
        "user": {
            "id": user["id"],
            "name": user["name"],
            "email": user["email"]
        }
    })


# ============================================================
# ERROR HANDLING
# ============================================================

@app.errorhandler(404)
def not_found(error):

    return jsonify({
        "success": False,
        "message": "API endpoint not found."
    }), 404


@app.errorhandler(500)
def internal_error(error):

    return jsonify({
        "success": False,
        "message": "Internal server error."
    }), 500


# ============================================================
# START SERVER
# ============================================================

if __name__ == "__main__":

    init_database()

    print("=" * 60)
    print("SIH INDIAN STANDARDS RECOMMENDATION BACKEND")
    print("=" * 60)
    print("Server     : http://127.0.0.1:5000")
    print("Health     : http://127.0.0.1:5000/api/health")
    print("Standards  : http://127.0.0.1:5000/api/standards")
    print("Search     : http://127.0.0.1:5000/api/standards/search?q=LED")
    print("Recommend  : http://127.0.0.1:5000/api/recommend")
    print("Signup     : http://127.0.0.1:5000/api/auth/signup")
    print("Login      : http://127.0.0.1:5000/api/auth/login")
    print("=" * 60)

    app.run(debug=True)