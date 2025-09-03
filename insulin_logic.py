from datetime import datetime, timedelta
from database import get_user_prescription, save_user_prescription, log_dose_entry

class InsulinTracker:
    def __init__(self):
        # Default prescription based on your original code
        self.default_prescription = {
            "breakfast": {"insulin": "Humalog", "dose": 10, "type": "rapid", "onset": 15},
            "lunch": {"insulin": "Regular", "dose": 8, "type": "short", "onset": 30},
            "dinner": {"insulin": "Novolin N", "dose": 12, "type": "intermediate", "onset": 60}
        }

    def get_user_prescription(self, phone_number):
        """Get user's prescription from database or return default"""
        prescription = get_user_prescription(phone_number)
        return prescription if prescription else self.default_prescription

    def check_meal_and_dose(self, meal, phone_number, meal_taken=None, dose_taken=None,
                           actual_dose=None, current_time=None, meal_time=None):
        """
        Process meal and insulin dose checking logic based on your original code
        Returns appropriate response message
        """
        prescription = self.get_user_prescription(phone_number)

        if meal not in prescription:
            return "❌ Invalid meal selected. Please choose breakfast, lunch, or dinner."

        insulin_info = prescription[meal]

        # Step 1: Check if meal was taken
        if meal_taken is None:
            return f"Did you take your {meal}? Please reply 'yes' or 'no'."

        if meal_taken.lower() == "no":
            return f"⚠️ Take your {meal} meal, and before that take your insulin {insulin_info['insulin']} ({insulin_info['dose']} units)."

        # Step 2: Meal taken, now check insulin dose
        if dose_taken is None:
            return f"Great! Did you take your {insulin_info['insulin']} dose? Please reply 'yes' or 'no'."

        if dose_taken.lower() == "yes":
            if actual_dose is None:
                return "Enter the amount of dose you took:"

            try:
                dose_amount = float(actual_dose)

                # Log the dose entry
                log_dose_entry(phone_number, meal, dose_amount, insulin_info['dose'])

                if dose_amount > insulin_info['dose']:
                    return "⚠️ Overdose!"
                elif dose_amount < insulin_info['dose']:
                    return "⚠️ Underdose!"
                else:
                    return "✅ Correct dose taken."

            except ValueError:
                return "Please enter a valid number for the dose amount."

        else:
            # Step 3: Missed dose, calculate gap and suggest new dose
            if current_time is None or meal_time is None:
                return "Enter current time (HH:MM):"

            try:
                current_dt = datetime.strptime(current_time, "%H:%M")
                meal_dt = datetime.strptime(meal_time, "%H:%M")

                # Handle day boundary crossing
                if current_dt < meal_dt:
                    current_dt += timedelta(days=1)

                gap_minutes = (current_dt - meal_dt).total_seconds() / 60

                if gap_minutes > insulin_info['onset']:
                    # Example calculation: reduce dose proportionally (adjustable formula)
                    new_dose = insulin_info['dose'] * 0.8
                    return f"⚠️ Gap beyond onset. Take reduced dose: {new_dose:.1f} units"
                else:
                    return f"✅ Take full dose now within onset limit."

            except ValueError:
                return "Please use correct time format (HH:MM). Example: 14:30"

    def get_prescription_display(self, phone_number):
        """Get formatted prescription for display"""
        prescription = self.get_user_prescription(phone_number)

        display = "📋 Your Current Prescription:\n\n"

        for meal, info in prescription.items():
            display += f"🍽️ {meal.title()}:\n"
            display += f"   💉 Insulin: {info['insulin']}\n"
            display += f"   📊 Dose: {info['dose']} units\n"
            display += f"   ⏱️ Type: {info['type']} (onset: {info['onset']} min)\n\n"

        display += "⚠️ Always consult your doctor before making any changes to your insulin regimen."

        return display
