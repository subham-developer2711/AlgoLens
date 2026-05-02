from flask import Flask, request, jsonify
from flask_cors import CORS
import os

from analysis import process_data

app = Flask(__name__)
CORS(app)

UPLOAD_FOLDER = "uploads"
os.makedirs(UPLOAD_FOLDER, exist_ok=True)


# ---------------------------
# HEALTH CHECK (optional but useful)
# ---------------------------
from flask import render_template

@app.route("/")
def home():
    return render_template("index.html")


# ---------------------------
# MAIN UPLOAD ROUTE
# ---------------------------
@app.route("/upload", methods=["POST"])
def upload_file():

    try:
        # check file exists
        if "file" not in request.files:
            return jsonify({"error": "No file uploaded"}), 400

        file = request.files["file"]

        if file.filename == "":
            return jsonify({"error": "Empty filename"}), 400

        # save file locally
        filepath = os.path.join(UPLOAD_FOLDER, file.filename)
        file.save(filepath)

        # run your ML pipeline
        result = process_data(filepath)

        return jsonify(result)

    except Exception as e:
        print("🔥 BACKEND ERROR:", str(e))

        return jsonify({
            "error": "Backend processing failed",
            "details": str(e)
        }), 500


# ---------------------------
# RUN SERVER
# ---------------------------
if __name__ == "__main__":
    app.run(debug=True)