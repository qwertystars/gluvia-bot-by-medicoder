# scheduler.py
from apscheduler.schedulers.background import BackgroundScheduler
from database import get_last_meal, get_all_users, DatabaseManager
from config import TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN, TWILIO_WHATSAPP_NUMBER
from datetime import datetime, timedelta
import sqlite3
from config import DB_PATH
import logging
import asyncio
from typing import Dict, List, Any

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Initialize Twilio client with error handling
try:
    from twilio.rest import Client
    client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)
    logger.info("Twilio client initialized successfully")
except Exception as e:
    logger.error(f"Failed to initialize Twilio client: {e}")
    client = None

class ReminderScheduler:
    """Enhanced reminder scheduler for WhatsApp automation"""

    def __init__(self):
        self.scheduler = BackgroundScheduler()
        self.db = DatabaseManager()
        self.is_running = False

    async def start(self):
        """Start the reminder scheduler"""
        if not self.is_running:
            # Schedule periodic checks
            self.scheduler.add_job(
                func=self._check_all_reminders,
                trigger="interval",
                minutes=15,  # Check every 15 minutes
                id='reminder_check',
                replace_existing=True
            )

            # Schedule daily health reports
            self.scheduler.add_job(
                func=self._send_daily_reports,
                trigger="cron",
                hour=19,  # 7 PM daily
                id='daily_reports',
                replace_existing=True
            )

            # Schedule weekly summaries
            self.scheduler.add_job(
                func=self._send_weekly_summaries,
                trigger="cron",
                day_of_week='sun',
                hour=18,  # 6 PM on Sundays
                id='weekly_summaries',
                replace_existing=True
            )

            self.scheduler.start()
            self.is_running = True
            logger.info("✅ Reminder scheduler started")

    async def stop(self):
        """Stop the reminder scheduler"""
        if self.is_running:
            self.scheduler.shutdown()
            self.is_running = False
            logger.info("🛑 Reminder scheduler stopped")

    async def schedule_reminder(self, user_id: int, reminder_type: str, schedule_time: str, message: str) -> int:
        """Schedule a new reminder for a user"""
        def _schedule():
            conn = sqlite3.connect(self.db.db_path)
            c = conn.cursor()

            c.execute("""
                INSERT INTO reminders (user_id, reminder_type, schedule_time, message)
                VALUES (?, ?, ?, ?)
            """, (user_id, reminder_type, schedule_time, message))

            reminder_id = c.lastrowid
            conn.commit()
            conn.close()
            return reminder_id

        return await self.db._run_sync(_schedule)

    def _check_all_reminders(self):
        """Check and send all due reminders"""
        try:
            asyncio.create_task(self._async_check_reminders())
        except Exception as e:
            logger.error(f"Error in reminder check: {e}")

    async def _async_check_reminders(self):
        """Async version of reminder checking"""
        try:
            # Get all active reminders
            reminders = await self._get_active_reminders()
            current_time = datetime.now().time()

            for reminder in reminders:
                reminder_time = datetime.strptime(reminder['schedule_time'], '%H:%M:%S').time()

                # Check if reminder is due (within 15 minutes)
                if self._is_reminder_due(reminder_time, current_time):
                    await self._send_reminder(reminder)
                    await self._update_reminder_sent(reminder['id'])

        except Exception as e:
            logger.error(f"Error checking reminders: {e}")

    async def _get_active_reminders(self) -> List[Dict[str, Any]]:
        """Get all active reminders that haven't been sent today"""
        def _get():
            conn = sqlite3.connect(self.db.db_path)
            conn.row_factory = sqlite3.Row
            c = conn.cursor()

            today = datetime.now().date()

            c.execute("""
                SELECT r.*, wc.phone_number 
                FROM reminders r
                JOIN whatsapp_customers wc ON r.user_id = wc.id
                WHERE r.is_active = 1 
                AND (r.last_sent IS NULL OR date(r.last_sent) < ?)
            """, (today,))

            rows = c.fetchall()
            conn.close()

            return [dict(row) for row in rows]

        return await self.db._run_sync(_get)

    def _is_reminder_due(self, reminder_time, current_time) -> bool:
        """Check if a reminder is due within the current 15-minute window"""
        # Convert times to minutes for easier comparison
        reminder_minutes = reminder_time.hour * 60 + reminder_time.minute
        current_minutes = current_time.hour * 60 + current_time.minute

        # Check if within 15-minute window
        return abs(reminder_minutes - current_minutes) <= 15

    async def _send_reminder(self, reminder: Dict[str, Any]):
        """Send a reminder message"""
        try:
            from whatsapp_automation.whatsapp_service import WhatsAppService
            whatsapp_service = WhatsAppService()

            # Get user profile for personalization
            user_profile = await self.db.get_user_profile(reminder['user_id'])

            # Customize message based on reminder type
            if reminder['reminder_type'] == 'insulin':
                await whatsapp_service.send_reminder_notification(
                    reminder['phone_number'],
                    'insulin',
                    {
                        'time': reminder['schedule_time'],
                        'notes': reminder['message']
                    }
                )
            elif reminder['reminder_type'] == 'glucose':
                await whatsapp_service.send_reminder_notification(
                    reminder['phone_number'],
                    'glucose',
                    {
                        'timing': reminder['message'] or 'routine check'
                    }
                )
            else:
                await whatsapp_service.send_message(
                    reminder['phone_number'],
                    reminder['message'] or "⏰ Health reminder: Time for your scheduled activity!"
                )

            logger.info(f"✅ Reminder sent to {reminder['phone_number']} ({reminder['reminder_type']})")

        except Exception as e:
            logger.error(f"❌ Failed to send reminder: {e}")

    async def _update_reminder_sent(self, reminder_id: int):
        """Update reminder last_sent timestamp"""
        def _update():
            conn = sqlite3.connect(self.db.db_path)
            c = conn.cursor()

            c.execute("""
                UPDATE reminders SET last_sent = CURRENT_TIMESTAMP WHERE id = ?
            """, (reminder_id,))

            conn.commit()
            conn.close()

        await self.db._run_sync(_update)

    def _send_daily_reports(self):
        """Send daily health reports to all users"""
        try:
            asyncio.create_task(self._async_send_daily_reports())
        except Exception as e:
            logger.error(f"Error sending daily reports: {e}")

    async def _async_send_daily_reports(self):
        """Send daily reports asynchronously"""
        try:
            from whatsapp_automation.whatsapp_service import WhatsAppService
            whatsapp_service = WhatsAppService()

            customers = await self.db.get_all_customers()

            for customer in customers:
                # Check if user wants daily reports
                user_profile = await self.db.get_user_profile(customer['id'])
                settings = user_profile.get('settings', {})

                if settings.get('daily_reports', True):  # Default to True
                    # Generate report data
                    report_data = await self._generate_daily_report(customer['id'])

                    if report_data['has_activity']:
                        await whatsapp_service.send_health_report(
                            customer['phone_number'],
                            report_data
                        )

                        logger.info(f"📊 Daily report sent to {customer['phone_number']}")

        except Exception as e:
            logger.error(f"Error in daily reports: {e}")

    async def _generate_daily_report(self, user_id: int) -> Dict[str, Any]:
        """Generate daily report data for a user"""
        try:
            # Get today's data
            glucose_readings = await self.db.get_recent_glucose_readings(user_id, days=1)
            insulin_doses = await self.db.get_recent_insulin_doses(user_id, days=1)

            has_activity = len(glucose_readings) > 0 or len(insulin_doses) > 0

            if glucose_readings:
                avg_glucose = sum(r['glucose_level'] for r in glucose_readings) / len(glucose_readings)
                in_range_count = sum(1 for r in glucose_readings if 80 <= r['glucose_level'] <= 130)
                in_range_percent = (in_range_count / len(glucose_readings)) * 100
            else:
                avg_glucose = 0
                in_range_percent = 0

            return {
                'has_activity': has_activity,
                'avg_glucose': avg_glucose,
                'readings_count': len(glucose_readings),
                'last_reading': glucose_readings[0] if glucose_readings else {},
                'trend': 'stable',
                'insulin_doses': len(insulin_doses),
                'last_insulin': insulin_doses[0]['dose'] if insulin_doses else 'N/A',
                'in_range_percent': in_range_percent,
                'recommendations': 'Great job tracking your health today! Keep it up.' if has_activity else 'Remember to log your readings for better health insights.'
            }

        except Exception as e:
            logger.error(f"Error generating daily report: {e}")
            return {'has_activity': False}

# Legacy functions for backward compatibility
def send_reminder(user_id, meal):
    """Legacy function - Send reminder message to user"""
    try:
        if client is None:
            logger.error("Twilio client not initialized, cannot send reminder")
            return False

        message_body = f"⚠️ Reminder: It's time for your {meal} insulin!\n\nType 'hi' to start tracking."

        message = client.messages.create(
            body=message_body,
            from_=TWILIO_WHATSAPP_NUMBER,
            to=user_id
        )

        logger.info(f"Reminder sent to {user_id} for {meal}: {message.sid}")
        return True

    except Exception as e:
        logger.error(f"Failed to send reminder to {user_id}: {e}")
        return False

def check_reminders():
    """Legacy function - Check if any users need reminders"""
    try:
        users = get_all_users()
        current_hour = datetime.now().hour
        current_date = datetime.now().strftime("%Y-%m-%d")

        # Define meal times
        meal_times = {
            'breakfast': (7, 9),    # 7-9 AM
            'lunch': (12, 14),      # 12-2 PM
            'dinner': (18, 20)      # 6-8 PM
        }

        for user_id in users:
            for meal, (start_hour, end_hour) in meal_times.items():
                if start_hour <= current_hour < end_hour:
                    # Check if user already logged this meal today
                    last_meal = get_last_meal(user_id, meal)

                    if last_meal:
                        last_meal_date = last_meal[0].split()[0]  # Extract date part
                        if last_meal_date == current_date:
                            continue  # Already logged today

                    # Send reminder
                    send_reminder(user_id, meal)

        logger.info("Reminder check completed")

    except Exception as e:
        logger.error(f"Error in check_reminders: {e}")

def setup_scheduler():
    """Legacy function - Set up the reminder scheduler"""
    scheduler = BackgroundScheduler()

    # Schedule reminder checks every 30 minutes
    scheduler.add_job(
        func=check_reminders,
        trigger="interval",
        minutes=30,
        id='reminder_check'
    )

    scheduler.start()
    logger.info("Reminder scheduler started")

    return scheduler
