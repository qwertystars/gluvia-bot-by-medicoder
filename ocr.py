# ocr.py
import os
import re
import json
import base64
import io
from PIL import Image
import fitz  # PyMuPDF for PDF processing
from openai import OpenAI
from dotenv import load_dotenv
import logging

load_dotenv(override=True)

logger = logging.getLogger(__name__)

client = OpenAI(
    base_url=os.getenv("OPENROUTER_API_BASE_URL"),
    api_key=os.getenv("OPENROUTER_API_KEY")
)

def convert_pdf_to_images(pdf_bytes):
    """Convert PDF bytes to list of base64-encoded images"""
    try:
        doc = fitz.open(stream=pdf_bytes, filetype="pdf")
        images = []

        for page_num in range(len(doc)):
            page = doc.load_page(page_num)
            pix = page.get_pixmap()
            img_data = pix.tobytes("png")
            img_base64 = base64.b64encode(img_data).decode('utf-8')
            images.append(img_base64)

        doc.close()
        return images
    except Exception as e:
        logger.error(f"Error converting PDF to images: {e}")
        return []

def process_image_bytes(image_bytes):
    """Convert image bytes to base64"""
    try:
        # Validate and convert image
        img = Image.open(io.BytesIO(image_bytes))

        # Convert to RGB if necessary
        if img.mode not in ('RGB', 'L'):
            img = img.convert('RGB')

        # Resize if too large (max 2048x2048)
        max_size = 2048
        if img.width > max_size or img.height > max_size:
            img.thumbnail((max_size, max_size), Image.Resampling.LANCZOS)

        # Convert to base64
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        img_base64 = base64.b64encode(buffer.getvalue()).decode('utf-8')

        return img_base64
    except Exception as e:
        logger.error(f"Error processing image: {e}")
        return None

def run_ocr(base64_images: list[str]):
    """
    Send a list of base64-encoded images to the AI
    and return structured prescription JSON.
    """
    try:
        image_parts = [
            {
                "type": "image_url",
                "image_url": {"url": f"data:image/png;base64,{img}"},
            }
            for img in base64_images
        ]

        # Extract prescription data
        prescription_prompt = {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": """You are an OCR and prescription extraction assistant.

Extract ONLY insulin prescriptions from the image(s) and return them in **strict JSON** format like this:

{
    "breakfast": {"insulin": "Humalog", "dose": 10, "type": "rapid", "onset": 15},
    "lunch": {"insulin": "Novolin R", "dose": 15, "type": "short", "onset": 30},
    "dinner": {"insulin": "NPH", "dose": 20, "type": "intermediate", "onset": 60},
    "bedtime": {"insulin": "Glargine", "dose": 34, "type": "long", "onset": 120},
    "snack": {"insulin": "Mix 70/30", "dose": 18, "type": "mixed", "onset": 30}
}

Rules:
- Ignore all non-insulin medicines.
- If a meal is missing in the prescription, leave it out of the JSON.
- If a unit is missing in the prescription, leave it out of the JSON.
- Use the closest matching insulin type (rapid, long, short, intermediate, mixed).
- Dose must be a number (units of insulin).
- Include onset time in minutes (rapid: 15, short: 30, intermediate: 60, long: 120, mixed: 30).
- Output only valid JSON (no explanation).
""",
                },
                *image_parts,
            ],
        }

        completion = client.chat.completions.create(
            model="meta-llama/llama-4-maverick:free",
            messages=[prescription_prompt],
        )

        output_str = completion.choices[0].message.content.strip()
        clean_str = re.sub(r"^```json\s*|\s*```$", "", output_str, flags=re.DOTALL)
        prescription = json.loads(clean_str)

        # Extract doctor and clinic info
        info_prompt = {
            "role": "user",
            "content": [
                {
                    "type": "text",
                    "text": """You are an OCR and prescription extraction assistant.
Extract ONLY doctor name, clinic name, doctor's phone number (not for appointment), doctor's email, and date from the image(s) and return them in **strict JSON** format like this:
{
    "doctor_name": "Dr. John Smith",
    "doctor_phone": "91+1234567890",
    "doctor_email": "john.smith@example.com",
    "clinic_name": "Health Clinic",
    "date": "2023-10-05"
}
If any field is missing, leave it out of the JSON.
Output only valid JSON (no explanation).""",
                },
                *image_parts,
            ],
        }

        completion = client.chat.completions.create(
            model="meta-llama/llama-4-maverick:free",
            messages=[info_prompt],
        )

        output_str = completion.choices[0].message.content.strip()
        clean_str = re.sub(r"^```json\s*|\s*```$", "", output_str, flags=re.DOTALL)
        info = json.loads(clean_str)

        logger.info(f"OCR extracted prescription: {prescription}")
        logger.info(f"OCR extracted info: {info}")

        return prescription, info

    except Exception as e:
        logger.error(f"Error in OCR processing: {e}")
        return {}, {}
