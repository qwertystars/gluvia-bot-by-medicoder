# app.py
from fastapi import FastAPI, Form, Request
from fastapi.responses import PlainTextResponse
from twilio.twiml.messaging_response import MessagingResponse
from datetime import datetime
import logging
from database import init_db, get_user_state, update_user_state, clear_user_state
from insulin_logic import InsulinTracker
from message_processor import MessageProcessor

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Insulin Tracker Bot",
    description="A Twilio SMS chatbot to help manage insulin doses and meal tracking",
    version="1.0.0"
)

# Initialize components
init_db()
insulin_tracker = InsulinTracker()
message_processor = MessageProcessor(insulin_tracker)

@app.post("/webhook")
async def webhook(Body: str = Form(...), From: str = Form(...)):
    """Handle incoming SMS messages via Twilio"""
    try:
        incoming_msg = Body.strip()
        from_number = From

        logger.info(f"Received message from {from_number}: {incoming_msg}")

        # Process the message and get response
        response_text = message_processor.process_message(incoming_msg, from_number)

        # Create Twilio response
        resp = MessagingResponse()
        msg = resp.message()
        msg.body(response_text)

        logger.info(f"Sending response to {from_number}: {response_text}")

        return PlainTextResponse(content=str(resp), media_type="application/xml")

    except Exception as e:
        logger.error(f"Error processing message: {e}")
        resp = MessagingResponse()
        msg = resp.message()
        msg.body("Sorry, I encountered an error. Please try again.")
        return PlainTextResponse(content=str(resp), media_type="application/xml")

@app.get("/status")
async def status():
    """Health check endpoint"""
    return {"status": "Insulin Tracker Bot is running", "timestamp": datetime.now().isoformat()}

@app.get("/")
async def root():
    """Root endpoint with bot information"""
    return {
        "message": "🩺 Insulin Tracker Bot API",
        "description": "Send SMS to the configured Twilio number to interact with the bot",
        "endpoints": {
            "webhook": "/webhook (POST) - Twilio SMS webhook",
            "status": "/status (GET) - Health check"
        }
    }
