#!/usr/bin/env python3
"""
Test script for the Insulin Tracker Bot
Tests the core functionality without needing Twilio setup
"""

from insulin_logic import InsulinTracker
from message_processor import MessageProcessor
from database import init_db

def test_bot():
    """Test the bot functionality locally"""
    print("🩺 Testing Insulin Tracker Bot\n")

    # Initialize components
    init_db()
    insulin_tracker = InsulinTracker()
    message_processor = MessageProcessor(insulin_tracker)

    # Test phone number
    test_phone = "+1234567890"

    print("=== Testing Main Menu ===")
    response = message_processor.process_message("start", test_phone)
    print(response)
    print()

    print("=== Testing Breakfast Tracking ===")
    response = message_processor.process_message("1", test_phone)
    print(response)
    print()

    print("=== Testing Prescription View ===")
    response = message_processor.process_message("4", test_phone)
    print(response)
    print()

    print("=== Testing Help ===")
    response = message_processor.process_message("6", test_phone)
    print(response)
    print()

    print("✅ Test completed successfully!")

if __name__ == "__main__":
    test_bot()
