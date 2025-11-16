from flask import Flask, request, jsonify, render_template
from flask_cors import CORS
from bson import ObjectId
import datetime
import jwt as pyjwt

from config import Config
from models import mongo, users, skills
from utils import token_required

app = Flask(__name__, template_folder="templates", static_folder="static")
app.config["MONGO_URI"] = Config.MONGO_URI
mongo.init_app(app)
CORS(app)


# Convert Mongo document to JSON
def to_json(doc):
    doc["_id"] = str(doc["_id"])
    return doc


# ============================
# AUTH: LOGIN
# ============================
@app.route("/api/auth/login", methods=["POST"])
def login():
    data = request.json

    user = users().find_one({
        "email": data["email"],
        "password": data["password"]
    })

    if not user:
        return jsonify({"error": "Invalid credentials"}), 401

    token = pyjwt.encode(
        {
            "user_id": str(user["_id"]),
            "exp": datetime.datetime.utcnow() + datetime.timedelta(days=1)
        },
        Config.JWT_SECRET,
        algorithm="HS256"
    )

    return jsonify({"token": token})


# ============================
# AUTH: REGISTER
# ============================
@app.route("/api/auth/register", methods=["POST"])
def register():
    data = request.json

    if users().find_one({"email": data["email"]}):
        return jsonify({"error": "Email exists"}), 400

    users().insert_one({
        "name": data["name"],
        "email": data["email"],
        "password": data["password"],
        "created_at": datetime.datetime.utcnow()
    })

    return jsonify({"message": "Registered"}), 201


# ============================
# POST NEW SKILL
# ============================
@app.route("/api/skills", methods=["POST"])
@token_required
def post_skill(current_user):
    try:
        data = request.json
        print("📥 Incoming skill data:", data)

        # Ensure required fields exist
        required_fields = [
            "skillName", "category", "proficiency", "description",
            "experience", "availability", "location"
        ]

        for field in required_fields:
            if field not in data:
                return jsonify({"error": f"Missing field: {field}"}), 400

        # Construct final MongoDB object
        new_skill = {
            "user_id": str(current_user["_id"]),
            "skill_name": data["skillName"],
            "category": data["category"],
            "proficiency": data["proficiency"],
            "description": data["description"],
            "experience": int(data["experience"]),
            "availability": data["availability"],
            "location": data["location"],
            "created_at": datetime.datetime.utcnow()
        }

        print("📝 Final skill object:", new_skill)

        # Insert into MongoDB
        result = skills().insert_one(new_skill)

        print("✅ Inserted Skill ID:", result.inserted_id)

        return jsonify({"message": "Skill added successfully!"}), 201

    except Exception as e:
        print("❌ Error inserting skill:", e)
        return jsonify({"error": "Server error while adding skill"}), 500


# ============================
# FETCH USER SKILLS
# ============================
@app.route("/api/user/skills", methods=["GET"])
@token_required
def my_skills(current_user):
    uid = str(current_user["_id"])
    data = [to_json(s) for s in skills().find({"user_id": uid})]
    return jsonify({"skills": data})


# ============================
# BROWSE ALL SKILLS
# ============================
@app.route("/api/skills/browse", methods=["GET"])
def browse_skills():
    data = [to_json(s) for s in skills().find({})]
    return jsonify({"skills": data})


# ============================
# FRONTEND ROUTES
# ============================
@app.route("/")
def home(): return render_template("index.html")

@app.route("/login")
def login_page(): return render_template("login.html")

@app.route("/register")
def register_page(): return render_template("register.html")

@app.route("/dashboard")
def dashboard(): return render_template("daskboard.html")

@app.route("/post-skill")
def post_skill_page(): return render_template("post-skill.html")

@app.route("/my-skills")
def my_skills_page(): return render_template("my-skills.html")

@app.route("/skills-browse")
def browse_page(): return render_template("skills-browse.html")


if __name__ == "__main__":
    print("🔥 Flask running:", __file__)
    app.run(host='0.0.0.0', port=5000, debug=True)
