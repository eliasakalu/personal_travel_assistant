import os
import json
from flask import Flask, request, jsonify, session, render_template
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent / ".env")

from metta_engine import MeTTaEngine
from intent_parser import IntentParser
from guardrail import Guardrail, TripPlan

app = Flask(__name__)
app.secret_key = "yourguide-2025"

# Simple JSON file as user storage 
USERS_FILE = Path(__file__).parent / "users.json"


def load_users() -> dict:
    if USERS_FILE.exists():
        return json.loads(USERS_FILE.read_text())
    return {}


def save_users(users: dict):
    USERS_FILE.write_text(json.dumps(users, indent=2))


def build_user_atoms(user_id: str, p: dict) -> str:
    # Converts the registration form data into MeTTa atoms
    # and injects them into the live AtomSpace
    lines = [
        f"(budget {user_id} {p['budget']})",
        f"(daily-limit {user_id} {p['daily_limit']})",
        f"(dietary {user_id} {p['dietary']})",
        f"(max-travel-hour {user_id} {p['max_travel_hours']})",
        f"(passport {user_id} {p['passport']})",
        f"(altitude-limit {user_id} {p['altitude_limit']})",
        f"(hotel-preference {user_id} {p['hotel_preference']})",
        f"(travel-style {user_id} {p['travel_style']})",
        f"(group-size {user_id} {p['group_size']})",
        f"(speaks {user_id} {p['language']})",
    ]
    return "\n".join(lines)


engine   = MeTTaEngine()
parser   = IntentParser()
guardrail = Guardrail(engine)
print("YourGuide web app ready at http://localhost:5000")


# ── Routes ──────────────────────────────────────────────────

@app.route("/")
def index():
    if "user_id" in session:
        return render_template("home.html", username=session["username"])
    return render_template("index.html")


@app.route("/register", methods=["POST"])
def register():
    data     = request.json
    username = data.get("username", "").strip().lower().replace(" ", "_")
    password = data.get("password", "").strip()
    profile  = data.get("profile", {})

    if not username or not password:
        return jsonify({"error": "Username and password required."}), 400

    users = load_users()
    if username in users:
        return jsonify({"error": "Username already taken."}), 400

    users[username] = {"password": password, "profile": profile}
    save_users(users)

    user_id = f"user_{username}"
    engine.metta.run(build_user_atoms(user_id, profile))

    session["user_id"]  = user_id
    session["username"] = username
    return jsonify({"success": True})


@app.route("/login", methods=["POST"])
def login():
    data     = request.json
    username = data.get("username", "").strip().lower().replace(" ", "_")
    password = data.get("password", "").strip()

    users = load_users()
    if username not in users or users[username]["password"] != password:
        return jsonify({"error": "Wrong username or password."}), 401

    user_id = f"user_{username}"
    engine.metta.run(build_user_atoms(user_id, users[username]["profile"]))

    session["user_id"]  = user_id
    session["username"] = username
    return jsonify({"success": True})


@app.route("/logout")
def logout():
    session.clear()
    return jsonify({"success": True})


@app.route("/profile")
def profile():
    if "user_id" not in session:
        return jsonify({"error": "Not logged in."}), 401
    users = load_users()
    return jsonify(users[session["username"]]["profile"])


@app.route("/plan", methods=["POST"])
def plan():
    if "user_id" not in session:
        return jsonify({"error": "Not logged in."}), 401

    query = request.json.get("query", "").strip()
    if not query:
        return jsonify({"error": "Empty query."}), 400

    user_id = session["user_id"]

    try:
        intent      = parser.parse(query)
        intent.user = user_id  # always use the logged-in user

        trip = guardrail.intercept(intent)

        if trip is None:
            # Blocked — return which checks failed so UI can show them
            result = engine.verify(user_id, intent.destination, intent.days)
            return jsonify({
                "approved":    False,
                "destination": intent.destination,
                "days":        intent.days,
                "checks":      result.checks,
                "message":     result.message
            })

        return jsonify({
            "approved":    True,
            "destination": intent.destination.upper(),
            "days":        intent.days,
            "summary":     intent.summary,
            "checks":      trip.verification.checks,
            "itinerary":   trip.itinerary
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500


if __name__ == "__main__":
    app.run(debug=True, port=5000)