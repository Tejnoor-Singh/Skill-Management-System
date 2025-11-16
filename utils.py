import jwt as pyjwt
from flask import request, jsonify
from functools import wraps
from config import Config
from models import users
from bson import ObjectId

def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        auth_header = request.headers.get("Authorization")

        if not auth_header:
            print("❌ No Authorization header received")
            return jsonify({"error": "Missing token"}), 401

        try:
            # Extract "Bearer <token>"
            parts = auth_header.split(" ")

            if len(parts) != 2:
                print("❌ Invalid Authorization header format")
                return jsonify({"error": "Token invalid"}), 401

            token = parts[1]
            print("🔑 Token received:", token)

            # Decode JWT
            payload = pyjwt.decode(token, Config.JWT_SECRET, algorithms=["HS256"])
            print("🔍 Decoded token:", payload)

            user_id = payload.get("user_id") or payload.get("user_id".encode())

            if not user_id:
                print("❌ user_id missing in token")
                return jsonify({"error": "Invalid token"}), 401

            # Convert user_id string to MongoDB ObjectId
            user = users().find_one({"_id": ObjectId(user_id)})

            if not user:
                print("❌ No user found for this token")
                return jsonify({"error": "Invalid token"}), 401

        except Exception as e:
            print("❌ TOKEN ERROR:", e)
            return jsonify({"error": "Token invalid"}), 401

        return f(user, *args, **kwargs)

    return decorated
