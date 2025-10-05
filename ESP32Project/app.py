
import os
import time
import cv2
import numpy as np
import pytesseract
import pandas as pd
from flask import Flask, request, send_file

# === Set Tesseract path ===
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

app = Flask(__name__)

# ===== CONFIG =====
UPLOAD_FOLDER = "esp32_uploads"
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

EXCEL_FILE = "database.xlsx"
df = pd.read_excel(EXCEL_FILE)
valid_codes = df.iloc[:, 0].astype(str).tolist()
# convert to lowercase for case-insensitive matching
valid_codes_lower = [code.lower() for code in valid_codes]

print("✅ Valid codes loaded:", valid_codes_lower, flush=True)

# ===== ROUTE: UPLOAD IMAGE =====
@app.route("/upload", methods=["POST"])
def upload_image():
    try:
        img_data = request.data
        if not img_data:
            return "No data received", 400

        # Save raw JPEG
        filename = f"image_{int(time.time())}.jpg"
        filepath = os.path.join(UPLOAD_FOLDER, filename)
        with open(filepath, "wb") as f:
            f.write(img_data)

        # Decode image
        nparr = np.frombuffer(img_data, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        if img is None:
            print("❌ Failed to decode image", flush=True)
            print("Output: NON-COMPLIANT\n", flush=True)
            return "NON-COMPLIANT", 200

        # Preprocess image
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        blur = cv2.GaussianBlur(gray, (3, 3), 0)
        thresh = cv2.adaptiveThreshold(
            blur, 255,
            cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
            cv2.THRESH_BINARY,
            31, 2
        )

        # OCR
        text = pytesseract.image_to_string(thresh)
        words = text.split()
        cleaned_words = [word.lower().strip(".,()[]‘’\"") for word in words]

        # Determine compliance
        compliant = any(word in valid_codes_lower for word in cleaned_words) if cleaned_words else False
        result = "COMPLIANT" if compliant else "NON-COMPLIANT"

        # Print immediately
        print("📖 Extracted words:", cleaned_words, flush=True)
        print("Output:", result, flush=True)

        return result, 200

    except Exception as e:
        print("❌ Error during upload:", e, flush=True)
        return "NON-COMPLIANT", 200

# ===== ROUTE: GET LATEST IMAGE =====
@app.route("/capture", methods=["GET"])
def capture():
    try:
        files = sorted(
            [f for f in os.listdir(UPLOAD_FOLDER) if f.endswith(".jpg")],
            key=lambda x: os.path.getmtime(os.path.join(UPLOAD_FOLDER, x)),
            reverse=True
        )
        if not files:
            return "No images found", 404

        latest_file = os.path.join(UPLOAD_FOLDER, files[0])
        return send_file(latest_file, mimetype="image/jpeg")

    except Exception as e:
        print("❌ Error fetching image:", e, flush=True)
        return f"Internal Server Error: {e}", 500

# ===== RUN SERVER =====
if __name__ == "__main__":
    print("🚀 Server running on http://0.0.0.0:5000", flush=True)
    app.run(host="0.0.0.0", port=5000)

