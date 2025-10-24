from flask import Flask, render_template, request, jsonify
import requests
import os

app = Flask(__name__, static_folder="static", template_folder="templates")

FASTAPI_URL = os.getenv("FASTAPI_URL", "http://127.0.0.1:8000/chat/")

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/send", methods=["POST"])
def send():
    data = request.get_json()
    if not data or "message" not in data:
        return jsonify({"error": "No message"}), 400
    try:
        resp = requests.post(FASTAPI_URL, json={"message": data["message"]}, timeout=30)
        return jsonify(resp.json())
    except Exception as e:
        return jsonify({"reply": f"Error contacting backend: {e}"}), 500

if __name__ == "__main__":
    app.run(debug=True, port=5000)
