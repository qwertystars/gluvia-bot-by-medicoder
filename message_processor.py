"""
Insulin Tracker Bot - Message Processor
Handles incoming messages and manages insulin tracking conversations
"""

from database import get_user_state, update_user_state, clear_user_state
import logging

logger = logging.getLogger(__name__)

class MessageProcessor:
    def __init__(self, insulin_tracker):
        self.insulin_tracker = insulin_tracker

    def process_message(self, message, phone_number):
        """Process incoming message and return appropriate response"""
        original_message = message
        message = message.strip().lower()

        # Get current user state
        user_state = get_user_state(phone_number)

        # Handle ongoing conversations first
        if user_state and user_state.get('status') == 'tracking':
            return self._handle_tracking_conversation(message, phone_number, user_state['data'])

        # Handle main menu selections
        if message in ['1', 'breakfast', 'track breakfast']:
            update_user_state(phone_number, 'tracking', {'meal': 'breakfast', 'step': 'meal_taken'})
            return self.insulin_tracker.check_meal_and_dose('breakfast', phone_number)

        elif message in ['2', 'lunch', 'track lunch']:
            update_user_state(phone_number, 'tracking', {'meal': 'lunch', 'step': 'meal_taken'})
            return self.insulin_tracker.check_meal_and_dose('lunch', phone_number)

        elif message in ['3', 'dinner', 'track dinner']:
            update_user_state(phone_number, 'tracking', {'meal': 'dinner', 'step': 'meal_taken'})
            return self.insulin_tracker.check_meal_and_dose('dinner', phone_number)

        elif message in ['4', 'view prescription', 'prescription']:
            return self.insulin_tracker.get_prescription_display(phone_number)

        elif message in ['5', 'upload prescription', 'upload']:
            return "📤 Prescription upload feature coming soon! For now, please contact your healthcare provider to update your prescription in the system."

        elif message in ['6', 'help']:
            return self._show_help()

        # Handle menu options or reset to main menu for any other message
        else:
            return self._show_main_menu()

    def _show_main_menu(self):
        """Display the main menu"""
        return """🩺 Welcome to your Insulin Tracker Bot!

I'll help you manage your insulin doses and meals. Please choose an option:

1️⃣ Track Breakfast
2️⃣ Track Lunch  
3️⃣ Track Dinner
4️⃣ View my prescription
5️⃣ Upload prescription (photo/PDF)
6️⃣ Help

⚠️ IMPORTANT: Please upload your prescription first (option 5) for accurate tracking!

Just reply with the number (1-6) or type the meal name."""

    def _show_help(self):
        """Display help information"""
        return """📖 Help - Insulin Tracker Bot

**How to use:**
• Choose a meal option (1-3) to track your insulin
• View your current prescription (option 4)
• Upload your prescription for personalized tracking (option 5)

**Tracking Process:**
1. Tell me if you took your meal
2. Tell me if you took your insulin dose
3. If you took insulin, enter the amount
4. If you missed insulin, I'll help calculate timing

**Commands:**
• Type 'menu' anytime to return to main menu
• Type 'help' for this help message

⚠️ This bot is for tracking purposes only. Always consult your healthcare provider for medical advice."""

    def _handle_tracking_conversation(self, message, phone_number, data):
        """Handle multi-step tracking conversation"""
        meal = data['meal']
        step = data['step']

        if step == 'meal_taken':
            if message in ['yes', 'y']:
                update_user_state(phone_number, 'tracking', {'meal': meal, 'step': 'dose_taken'})
                return self.insulin_tracker.check_meal_and_dose(meal, phone_number, meal_taken='yes')
            elif message in ['no', 'n']:
                clear_user_state(phone_number)
                return self.insulin_tracker.check_meal_and_dose(meal, phone_number, meal_taken='no')
            else:
                return "Please reply 'yes' or 'no' - did you take your meal?"

        elif step == 'dose_taken':
            if message in ['yes', 'y']:
                update_user_state(phone_number, 'tracking', {'meal': meal, 'step': 'dose_amount'})
                return self.insulin_tracker.check_meal_and_dose(meal, phone_number, meal_taken='yes', dose_taken='yes')
            elif message in ['no', 'n']:
                update_user_state(phone_number, 'tracking', {'meal': meal, 'step': 'current_time'})
                return "Enter current time (HH:MM):"
            else:
                return "Please reply 'yes' or 'no' - did you take your insulin dose?"

        elif step == 'dose_amount':
            try:
                dose = float(message)
                clear_user_state(phone_number)
                return self.insulin_tracker.check_meal_and_dose(meal, phone_number, meal_taken='yes', dose_taken='yes', actual_dose=message)
            except ValueError:
                return "Please enter a valid number for the dose amount."

        elif step == 'current_time':
            update_user_state(phone_number, 'tracking', {'meal': meal, 'step': 'meal_time', 'current_time': message})
            return "Enter meal time (HH:MM):"

        elif step == 'meal_time':
            current_time = data.get('current_time')
            clear_user_state(phone_number)
            return self.insulin_tracker.check_meal_and_dose(meal, phone_number, meal_taken='yes', dose_taken='no', current_time=current_time, meal_time=message)

        return self._show_main_menu()
