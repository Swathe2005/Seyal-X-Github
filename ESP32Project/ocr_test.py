import cv2
import pytesseract
import numpy as np
import pandas as pd
import os

# === Set Tesseract path ===
pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

# Load Excel codes
EXCEL_FILE = "database.xlsx"
df = pd.read_excel(EXCEL_FILE)
valid_codes = df.iloc[:, 0].astype(str).tolist()
print("✅ Valid codes loaded:", valid_codes)

# Load image manually
image_path = "test.jpg"  # Make sure this file exists
if not os.path.exists(image_path):
    raise FileNotFoundError(f"{image_path} not found!")

img = cv2.imread(image_path)
if img is None:
    raise ValueError("Failed to read image. Make sure it is a valid JPEG.")

# Preprocess for OCR
gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
blur = cv2.GaussianBlur(gray, (3, 3), 0)
thresh = cv2.adaptiveThreshold(
    blur, 255,
    cv2.ADAPTIVE_THRESH_GAUSSIAN_C,
    cv2.THRESH_BINARY,
    31, 2
)

# Run OCR
text = pytesseract.image_to_string(thresh)
words = text.split()
print("📷 Extracted text:", text)
print("📖 Extracted words:", words)

# Compare with Excel codes
compliant = any(word in valid_codes for word in words)
print("✅ COMPLIANT" if compliant else "❌ NON-COMPLIANT")
