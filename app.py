from flask import Flask, request, jsonify
from flask_cors import CORS
import cv2
import numpy as np
from face_detector import count_faces
import logging

app = Flask(__name__)
CORS(app)  # Allow frontend requests

logging.basicConfig(level=logging.INFO)

@app.route("/")
def home():
    return "AI Exam Cheating Detection Backend Running"

@app.route("/analyze", methods=["POST"])
def analyze_frame():
    try:
        # Receive image from frontend
        file = request.files.get("frame")
        if not file:
            app.logger.warning("No frame received in request")
            return jsonify({"error": "No frame received"}), 400

        # Convert image to OpenCV format
        img_bytes = np.frombuffer(file.read(), np.uint8)
        frame = cv2.imdecode(img_bytes, cv2.IMREAD_COLOR)

        if frame is None:
            app.logger.warning("Failed to decode image from request")
            return jsonify({"error": "Failed to decode image"}), 400

        # Detect faces
        face_count = count_faces(frame)

        # Decision logic
        if face_count == 0:
            status = "No Face Detected"
        elif face_count == 1:
            status = "Normal"
        else:
            status = "Multiple Faces Detected"

        app.logger.info(f"Faces: {face_count} -> {status}")

        return jsonify({
            "faces": int(face_count),
            "status": status
        })

    except Exception as e:
        return jsonify({
            "error": "Processing failed",
            "details": str(e)
        }), 500


if __name__ == "__main__":
    app.run(debug=True)
