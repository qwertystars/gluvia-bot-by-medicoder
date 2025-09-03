#!/usr/bin/env python3
# test_twilio.py - Test Twilio configuration

from config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP_NUMBER

def test_twilio_credentials():
    """Test if Twilio credentials are valid"""
    try:
        from twilio.rest import Client
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

        # Get account info to verify credentials
        account = client.api.accounts(TWILIO_ACCOUNT_SID).fetch()
        print(f'✅ Twilio credentials valid')
        print(f'Account SID: {account.sid}')
        print(f'Account Status: {account.status}')
        return True

    except Exception as e:
        print(f'❌ Twilio credential error: {e}')
        return False

def test_send_message():
    """Test sending a message"""
    try:
        from twilio.rest import Client
        client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

        # Try to send a test message
        message = client.messages.create(
            body="🧪 Test message from Insulin Bot - If you receive this, the setup is working!",
            from_=TWILIO_WHATSAPP_NUMBER,
            to="whatsapp:+918100665928"  # Your WhatsApp number
        )

        print(f'✅ Test message sent successfully')
        print(f'Message SID: {message.sid}')
        print(f'Status: {message.status}')
        return True

    except Exception as e:
        print(f'❌ Failed to send test message: {e}')
        return False

if __name__ == "__main__":
    print("🔍 Testing Twilio Configuration...")
    print("=" * 50)

    print("\n1. Testing credentials...")
    if test_twilio_credentials():
        print("\n2. Testing message sending...")
        test_send_message()

    print("\n" + "=" * 50)
    print("Test completed!")
