#!/usr/bin/env python3
"""
Simple Twilio Insulin Tracker Bot
Main entry point for the FastAPI application
"""

import uvicorn
import logging
from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from ocr import convert_pdf_to_images, process_image_bytes, run_ocr
from dotenv import load_dotenv
import os

load_dotenv()

app = FastAPI()

@app.post("/upload")
async def upload_file(file: UploadFile = File(...)):
    try:
        # Validate file type
        if file.content_type not in ["application/pdf", "image/jpeg", "image/png"]:
            raise HTTPException(status_code=400, detail="Unsupported file type.")

        # Read file content
        file_content = await file.read()

        if file.content_type == "application/pdf":
            # Process PDF
            base64_images = convert_pdf_to_images(file_content)
        else:
            # Process image
            base64_image = process_image_bytes(file_content)
            if not base64_image:
                raise HTTPException(status_code=500, detail="Error processing image.")
            base64_images = [base64_image]

        # Run OCR
        prescription_data = run_ocr(base64_images)
        return {"prescription": prescription_data}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error processing file: {str(e)}")

@app.get("/status")
def health_check():
    return {"status": "OK"}

if __name__ == "__main__":
    logging.basicConfig(level=logging.INFO)
    logger = logging.getLogger(__name__)

    logger.info("🩺 Starting Insulin Tracker Bot...")
    logger.info("📱 Ready to receive Twilio SMS messages on /webhook")
    logger.info("🌐 Health check available at /status")
    logger.info("📖 API docs available at /docs")

    # Run the FastAPI app with uvicorn
    uvicorn.run(
        "app:app",
        host="0.0.0.0",
        port=5000,
        reload=True,
        log_level="info"
    )
