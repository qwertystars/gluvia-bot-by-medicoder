# 🩺 Insulin Tracker Chatbot - Twilio SMS Bot

A simple and effective SMS chatbot built with FastAPI and Twilio to help you track your insulin doses and meals. Based on your original Python insulin tracking logic, this bot provides an interactive menu-driven experience via SMS.

## 🚀 Features

- **Menu-driven interface** with 6 easy options
- **Meal tracking** for breakfast, lunch, and dinner
- **Insulin dose verification** and logging
- **Timing calculations** for missed doses
- **Prescription management** with default values
- **Conversation state tracking** for multi-step interactions
- **FastAPI with automatic API documentation**

## 📋 Menu Options

```
🩺 Welcome to your Insulin Tracker Bot!

1️⃣ Track Breakfast
2️⃣ Track Lunch  
3️⃣ Track Dinner
4️⃣ View my prescription
5️⃣ Upload prescription (photo/PDF)
6️⃣ Help
```

## 🛠 Setup Instructions

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Set up Twilio Account

1. Create a [Twilio account](https://www.twilio.com/try-twilio)
2. Get a phone number from your Twilio Console
3. Note down your Account SID and Auth Token

### 3. Configure Environment Variables

1. Copy the environment template:
   ```bash
   cp .env.example .env
   ```

2. Edit `.env` with your Twilio credentials:
   ```
   TWILIO_ACCOUNT_SID=your_account_sid_here
   TWILIO_AUTH_TOKEN=your_auth_token_here
   TWILIO_PHONE_NUMBER=your_twilio_phone_number_here
   SECRET_KEY=your_secret_key_here
   ```

### 4. Test the Bot Locally

```bash
python test_system.py
```

### 5. Run the Application

```bash
python main.py
```

The bot will start on `http://localhost:5000`

**FastAPI Features:**
- Interactive API documentation at `http://localhost:5000/docs`
- Alternative API docs at `http://localhost:5000/redoc`
- Health check at `http://localhost:5000/status`

### 6. Configure Twilio Webhook

1. In your Twilio Console, go to Phone Numbers → Manage → Active numbers
2. Click on your Twilio phone number
3. Set the webhook URL to: `https://your-domain.com/webhook`
4. Set HTTP method to `POST`

For local testing, use [ngrok](https://ngrok.com/):
```bash
ngrok http 5000
```

## 📱 How to Use

1. **Send SMS** to your Twilio phone number
2. **Type any message** to see the main menu
3. **Choose an option** by typing the number (1-6) or meal name
4. **Follow the prompts** for insulin tracking

### Example Conversation:

```
You: Hi
Bot: 🩺 Welcome to your Insulin Tracker Bot!
     1️⃣ Track Breakfast
     2️⃣ Track Lunch
     ...

You: 1
Bot: Did you take your breakfast? Please reply 'yes' or 'no'.

You: yes
Bot: Great! Did you take your Humalog dose? Please reply 'yes' or 'no'.

You: yes
Bot: Enter the amount of dose you took:

You: 10
Bot: ✅ Correct dose taken.
```

## 🔧 Default Prescription

The bot comes with a default prescription based on your original code:

- **Breakfast**: Humalog (10 units, rapid-acting, 15min onset)
- **Lunch**: Regular (8 units, short-acting, 30min onset)  
- **Dinner**: Novolin N (12 units, intermediate-acting, 60min onset)

## 📊 Core Features

### Meal Tracking Flow
1. Check if meal was taken
2. Check if insulin dose was taken
3. Verify dose amount or calculate timing for missed doses
4. Log results and provide feedback

### Dose Calculations
- **Correct dose**: Confirmation message
- **Overdose**: Warning message  
- **Underdose**: Alert message
- **Missed dose**: Time-based dose adjustment (80% if beyond onset time)

### Commands
- Type `menu` anytime to return to main menu
- Type `help` for assistance
- Type `start` to begin

## 🗂 File Structure

```
├── app.py                 # Main FastAPI application with Twilio webhook
├── insulin_logic.py       # Core insulin tracking logic
├── message_processor.py   # Message handling and menu system
├── database.py           # SQLite database functions
├── config.py             # Configuration settings
├── main.py               # Application entry point
├── test_system.py        # Local testing script
├── requirements.txt      # Python dependencies
├── .env.example          # Environment variables template
└── README.md            # This file
```

## 🚨 Important Notes

- This bot is for **tracking purposes only**
- **Always consult your healthcare provider** for medical advice
- The bot uses your original insulin calculation logic
- Data is stored locally in SQLite database
- All conversations are logged for your reference

## 🔍 Testing

Run the test script to verify functionality:

```bash
python test_system.py
```

This will test the menu system, meal tracking, and prescription display without needing Twilio setup.

## 📞 Support

- Check the `/status` endpoint for health monitoring
- Review logs for debugging information
- Ensure environment variables are correctly set
- Verify Twilio webhook configuration

## 🔒 Security

- Keep your Twilio credentials secure
- Use HTTPS for webhook URLs in production
- Consider adding authentication for sensitive operations
