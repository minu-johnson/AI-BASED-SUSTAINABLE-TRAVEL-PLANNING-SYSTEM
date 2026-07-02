"""
Input validation utilities for EcoVoyage application
Validates user inputs for security and data integrity
"""

import re
from datetime import datetime, timedelta
from config import Config

class Validator:
    """Validation utility class"""
    
    @staticmethod
    def validate_email(email):
        """Validate email format"""
        if not email or len(email) < 5:
            return False, "Email is required and must be at least 5 characters"
        
        email_regex = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        if not re.match(email_regex, email):
            return False, "Invalid email format"
        
        return True, "Valid"
    
    @staticmethod
    def validate_username(username):
        """Validate username"""
        if not username or len(username) < 3:
            return False, "Username must be at least 3 characters"
        
        if len(username) > 50:
            return False, "Username must be less than 50 characters"
        
        # Allow alphanumeric and underscores only
        if not re.match(r'^[a-zA-Z0-9_]+$', username):
            return False, "Username can only contain letters, numbers, and underscores"
        
        return True, "Valid"
    
    @staticmethod
    def validate_password(password):
        """Validate password strength"""
        if not password or len(password) < 6:
            return False, "Password must be at least 6 characters"
        
        if len(password) > 128:
            return False, "Password must be less than 128 characters"
        
        # Check for at least one letter and one number
        has_letter = bool(re.search(r'[a-zA-Z]', password))
        has_number = bool(re.search(r'\d', password))
        
        if not (has_letter and has_number):
            return False, "Password must contain at least one letter and one number"
        
        return True, "Valid"
    
    @staticmethod
    def validate_budget(budget_min, budget_max):
        """Validate budget range"""
        try:
            budget_min = float(budget_min)
            budget_max = float(budget_max)
        except (ValueError, TypeError):
            return False, "Budget values must be numbers"
        
        if budget_min < Config.MIN_BUDGET:
            return False, f"Minimum budget must be at least ${Config.MIN_BUDGET}"
        
        if budget_max > Config.MAX_BUDGET:
            return False, f"Maximum budget cannot exceed ${Config.MAX_BUDGET}"
        
        if budget_min >= budget_max:
            return False, "Minimum budget must be less than maximum budget"
        
        return True, "Valid"
    
    @staticmethod
    def validate_date_range(start_date, end_date):
        """Validate date range for itinerary"""
        try:
            # Parse dates
            if isinstance(start_date, str):
                start = datetime.strptime(start_date, '%Y-%m-%d')
            else:
                start = start_date
            
            if isinstance(end_date, str):
                end = datetime.strptime(end_date, '%Y-%m-%d')
            else:
                end = end_date
            
        except ValueError:
            return False, "Invalid date format. Use YYYY-MM-DD"
        
        # Check if start date is in the past
        today = datetime.now().replace(hour=0, minute=0, second=0, microsecond=0)
        if start < today:
            return False, "Start date cannot be in the past"
        
        # Check if end date is after start date
        if end <= start:
            return False, "End date must be after start date"
        
        # Check if duration is reasonable
        duration = (end - start).days
        if duration > Config.MAX_ITINERARY_DAYS:
            return False, f"Trip duration cannot exceed {Config.MAX_ITINERARY_DAYS} days"
        
        if duration < 1:
            return False, "Trip must be at least 1 day"
        
        return True, "Valid"
    
    @staticmethod
    def validate_eco_priority(eco_priority):
        """Validate eco priority value"""
        try:
            eco_priority = int(eco_priority)
        except (ValueError, TypeError):
            return False, "Eco priority must be a number"
        
        if eco_priority < 0 or eco_priority > 100:
            return False, "Eco priority must be between 0 and 100"
        
        return True, "Valid"
    
    @staticmethod
    def validate_safety_level(safety_level):
        """Validate safety level value"""
        try:
            safety_level = int(safety_level)
        except (ValueError, TypeError):
            return False, "Safety level must be a number"
        
        if safety_level < 0 or safety_level > 100:
            return False, "Safety level must be between 0 and 100"
        
        return True, "Valid"
    
    @staticmethod
    def validate_activities(activities):
        """Validate activities list"""
        if not isinstance(activities, list):
            return False, "Activities must be a list"
        
        if len(activities) == 0:
            return False, "Please select at least one activity"
        
        valid_activities = [
            'Beach', 'Culture', 'Adventure', 'Wellness', 'Nature',
            'History', 'Food', 'Photography', 'Wildlife', 'Diving',
            'Skiing', 'Hiking', 'Cruise', 'Romance', 'City'
        ]
        
        for activity in activities:
            if activity not in valid_activities:
                return False, f"Invalid activity: {activity}"
        
        return True, "Valid"
    
    @staticmethod
    def validate_climate(climate):
        """Validate climate preference"""
        valid_climates = ['Tropical', 'Cold', 'Temperate', 'Mediterranean', 'Any']
        
        if climate not in valid_climates:
            return False, f"Invalid climate. Choose from: {', '.join(valid_climates)}"
        
        return True, "Valid"
    
    @staticmethod
    def validate_destination_data(data):
        """Validate destination creation data"""
        required_fields = ['name', 'category', 'climate', 'avg_budget', 
                          'activities', 'eco_score', 'safety_score']
        
        # Check required fields
        for field in required_fields:
            if field not in data or data[field] is None:
                return False, f"Missing required field: {field}"
        
        # Validate name
        if len(data['name']) < 3:
            return False, "Destination name must be at least 3 characters"
        
        # Validate budget
        try:
            budget = float(data['avg_budget'])
            if budget < 0:
                return False, "Average budget cannot be negative"
        except ValueError:
            return False, "Invalid budget value"
        
        # Validate scores
        try:
            eco_score = int(data['eco_score'])
            safety_score = int(data['safety_score'])
            
            if not (0 <= eco_score <= 100):
                return False, "Eco score must be between 0 and 100"
            
            if not (0 <= safety_score <= 100):
                return False, "Safety score must be between 0 and 100"
        except ValueError:
            return False, "Invalid score values"
        
        # Validate activities
        is_valid, message = Validator.validate_activities(data['activities'])
        if not is_valid:
            return False, message
        
        # Validate climate
        is_valid, message = Validator.validate_climate(data['climate'])
        if not is_valid:
            return False, message
        
        return True, "Valid"
    
    @staticmethod
    def sanitize_string(text, max_length=500):
        """Sanitize string input to prevent XSS"""
        if not text:
            return ""
        
        # Remove any HTML tags
        text = re.sub(r'<[^>]+>', '', str(text))
        
        # Limit length
        text = text[:max_length]
        
        # Remove excessive whitespace
        text = ' '.join(text.split())
        
        return text
    
    @staticmethod
    def validate_rating(rating):
        """Validate travel rating"""
        try:
            rating = int(rating)
        except (ValueError, TypeError):
            return False, "Rating must be a number"
        
        if rating < 1 or rating > 5:
            return False, "Rating must be between 1 and 5"
        
        return True, "Valid"


class ItineraryValidator:
    """Specialized validator for itinerary creation"""
    
    @staticmethod
    def validate_itinerary_data(data):
        """Validate complete itinerary data"""
        required_fields = ['user_id', 'destination_id', 'start_date', 
                          'end_date', 'total_budget']
        
        # Check required fields
        for field in required_fields:
            if field not in data:
                return False, f"Missing required field: {field}"
        
        # Validate user_id and destination_id
        try:
            user_id = int(data['user_id'])
            dest_id = int(data['destination_id'])
            if user_id <= 0 or dest_id <= 0:
                return False, "Invalid user or destination ID"
        except ValueError:
            return False, "Invalid ID format"
        
        # Validate dates
        is_valid, message = Validator.validate_date_range(
            data['start_date'], 
            data['end_date']
        )
        if not is_valid:
            return False, message
        
        # Validate budget
        try:
            budget = float(data['total_budget'])
            if budget < Config.MIN_BUDGET:
                return False, f"Total budget must be at least ${Config.MIN_BUDGET}"
            if budget > Config.MAX_BUDGET:
                return False, f"Total budget cannot exceed ${Config.MAX_BUDGET}"
        except ValueError:
            return False, "Invalid budget value"
        
        return True, "Valid"


class PreferenceValidator:
    """Specialized validator for user preferences"""
    
    @staticmethod
    def validate_preference_data(data):
        """Validate user preference data"""
        # Validate budget if provided
        if 'budget_min' in data and 'budget_max' in data:
            is_valid, message = Validator.validate_budget(
                data['budget_min'], 
                data['budget_max']
            )
            if not is_valid:
                return False, message
        
        # Validate eco priority if provided
        if 'eco_priority' in data:
            is_valid, message = Validator.validate_eco_priority(data['eco_priority'])
            if not is_valid:
                return False, message
        
        # Validate safety level if provided
        if 'safety_level' in data:
            is_valid, message = Validator.validate_safety_level(data['safety_level'])
            if not is_valid:
                return False, message
        
        # Validate climate if provided
        if 'preferred_climate' in data and data['preferred_climate']:
            is_valid, message = Validator.validate_climate(data['preferred_climate'])
            if not is_valid:
                return False, message
        
        # Validate activities if provided
        if 'preferred_activities' in data and data['preferred_activities']:
            is_valid, message = Validator.validate_activities(data['preferred_activities'])
            if not is_valid:
                return False, message
        
        return True, "Valid"