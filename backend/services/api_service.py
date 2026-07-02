"""
External API Service for weather, maps, and safety information
Uses mock data for development, can be replaced with real API calls
"""

import random
from datetime import datetime, timedelta
from config import Config

class ExternalAPIService:
    """Service for external API integrations"""
    
    @staticmethod
    def get_weather_data(destination_name, date=None):
        """
        Get weather data for a destination
        In production, this would call a real weather API
        For now, returns mock data based on destination climate
        """
        # Mock weather data based on common patterns
        weather_patterns = {
            'Tropical': {
                'temp_range': (25, 32),
                'conditions': ['Sunny', 'Partly Cloudy', 'Rain Showers'],
                'humidity': (70, 90)
            },
            'Cold': {
                'temp_range': (-5, 10),
                'conditions': ['Snowy', 'Cloudy', 'Clear'],
                'humidity': (40, 60)
            },
            'Temperate': {
                'temp_range': (10, 25),
                'conditions': ['Sunny', 'Cloudy', 'Light Rain'],
                'humidity': (50, 70)
            },
            'Mediterranean': {
                'temp_range': (18, 30),
                'conditions': ['Sunny', 'Clear', 'Partly Cloudy'],
                'humidity': (45, 65)
            }
        }
        
        # Determine climate based on destination
        climate = ExternalAPIService._get_destination_climate(destination_name)
        pattern = weather_patterns.get(climate, weather_patterns['Temperate'])
        
        # Generate mock weather data
        temp = random.randint(pattern['temp_range'][0], pattern['temp_range'][1])
        condition = random.choice(pattern['conditions'])
        humidity = random.randint(pattern['humidity'][0], pattern['humidity'][1])
        
        return {
            'destination': destination_name,
            'date': date or datetime.now().strftime('%Y-%m-%d'),
            'temperature': temp,
            'condition': condition,
            'humidity': humidity,
            'forecast': ExternalAPIService._generate_forecast(pattern, 7)
        }
    
    @staticmethod
    def _generate_forecast(pattern, days):
        """Generate weather forecast for multiple days"""
        forecast = []
        for i in range(days):
            date = (datetime.now() + timedelta(days=i)).strftime('%Y-%m-%d')
            temp = random.randint(pattern['temp_range'][0], pattern['temp_range'][1])
            condition = random.choice(pattern['conditions'])
            
            forecast.append({
                'date': date,
                'temperature': temp,
                'condition': condition
            })
        
        return forecast
    
    @staticmethod
    def _get_destination_climate(destination_name):
        """Helper to determine climate from destination name"""
        from models import Destination
        
        destinations = Destination.get_all(approved_only=True)
        for dest in destinations:
            if dest['name'].lower() in destination_name.lower():
                return dest['climate']
        
        return 'Temperate'  # Default
    
    @staticmethod
    def get_safety_news(destination_name):
        """
        Get safety and news information for a destination
        In production, this would call news/safety APIs
        Returns mock data for development
        """
        # Mock safety scenarios
        safety_scenarios = [
            {
                'level': 'safe',
                'score': random.randint(85, 99),
                'alerts': [],
                'news': [
                    f'{destination_name} maintains excellent safety standards',
                    f'Tourism in {destination_name} continues to thrive',
                    f'Local authorities in {destination_name} enhance visitor security'
                ]
            },
            {
                'level': 'caution',
                'score': random.randint(60, 84),
                'alerts': [
                    {
                        'type': 'weather',
                        'severity': 'moderate',
                        'message': f'Seasonal weather changes expected in {destination_name}'
                    }
                ],
                'news': [
                    f'{destination_name} experiences normal seasonal variations',
                    f'Travel advisories updated for {destination_name}'
                ]
            },
            {
                'level': 'unsafe',
                'score': random.randint(30, 59),
                'alerts': [
                    {
                        'type': 'crisis',
                        'severity': 'high',
                        'message': f'Travel restrictions in effect for {destination_name}'
                    },
                    {
                        'type': 'health',
                        'severity': 'moderate',
                        'message': f'Health advisory issued for {destination_name}'
                    }
                ],
                'news': [
                    f'Authorities monitor situation in {destination_name}',
                    f'Alternative destinations recommended instead of {destination_name}'
                ]
            }
        ]
        
        # Randomly select a scenario (weighted towards safe)
        weights = [0.7, 0.25, 0.05]  # 70% safe, 25% caution, 5% unsafe
        scenario = random.choices(safety_scenarios, weights=weights)[0]
        
        return {
            'destination': destination_name,
            'safety_level': scenario['level'],
            'safety_score': scenario['score'],
            'alerts': scenario['alerts'],
            'news': scenario['news'],
            'last_updated': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        }
    
    @staticmethod
    def get_map_data(destination_name):
        """
        Get map and location data for a destination
        In production, this would call Google Maps or similar API
        Returns mock coordinates for development
        """
        # Mock coordinates for common destinations
        coordinates = {
            'bali': {'lat': -8.3405, 'lng': 115.0920},
            'reykjavik': {'lat': 64.1466, 'lng': -21.9426},
            'kyoto': {'lat': 35.0116, 'lng': 135.7681},
            'costa rica': {'lat': 9.7489, 'lng': -83.7534},
            'swiss alps': {'lat': 46.8182, 'lng': 8.2275},
            'santorini': {'lat': 36.3932, 'lng': 25.4615},
            'maldives': {'lat': 3.2028, 'lng': 73.2207},
            'new zealand': {'lat': -40.9006, 'lng': 174.8860},
            'barcelona': {'lat': 41.3874, 'lng': 2.1686},
            'norway': {'lat': 60.4720, 'lng': 8.4689}
        }
        
        # Find matching coordinates
        dest_key = destination_name.lower()
        for key, coords in coordinates.items():
            if key in dest_key:
                return {
                    'destination': destination_name,
                    'latitude': coords['lat'],
                    'longitude': coords['lng'],
                    'map_url': f"https://maps.google.com/?q={coords['lat']},{coords['lng']}",
                    'timezone': ExternalAPIService._get_timezone(coords['lat'])
                }
        
        # Default coordinates if not found
        return {
            'destination': destination_name,
            'latitude': 0.0,
            'longitude': 0.0,
            'map_url': f"https://maps.google.com/?q={destination_name}",
            'timezone': 'UTC'
        }
    
    @staticmethod
    def _get_timezone(latitude):
        """Helper to determine timezone from latitude"""
        if latitude > 60:
            return 'UTC+1'
        elif latitude > 30:
            return 'UTC+2'
        elif latitude > 0:
            return 'UTC+5'
        elif latitude > -30:
            return 'UTC-3'
        else:
            return 'UTC+10'
    
    @staticmethod
    def check_destination_safety(destination_id):
        """
        Check real-time safety for a destination
        This simulates checking multiple data sources
        Returns updated safety score
        """
        from models import Destination
        
        dest = Destination.get_by_id(destination_id)
        if not dest:
            return None
        
        # Get safety news
        safety_info = ExternalAPIService.get_safety_news(dest['name'])
        
        # Update safety score based on news
        current_score = dest['safety_score']
        new_score = safety_info['safety_score']
        
        # Average the scores to avoid dramatic changes
        updated_score = int((current_score + new_score) / 2)
        
        return {
            'destination_id': destination_id,
            'destination_name': dest['name'],
            'previous_score': current_score,
            'current_score': updated_score,
            'alerts': safety_info['alerts'],
            'recommendation': 'safe' if updated_score >= Config.SAFETY_THRESHOLD else 'unsafe'
        }
    
    @staticmethod
    def get_travel_tips(destination_name, activities):
        """
        Generate travel tips based on destination and activities
        Returns curated advice for travelers
        """
        tips = {
            'general': [
                f'Book accommodations in {destination_name} at least 2 months in advance',
                f'Learn basic local phrases to enhance your experience in {destination_name}',
                f'Check visa requirements for {destination_name} well before travel',
                'Purchase travel insurance for peace of mind',
                'Keep digital and physical copies of important documents'
            ],
            'Beach': [
                'Pack reef-safe sunscreen to protect marine life',
                'Bring water shoes for rocky beaches',
                'Stay hydrated and seek shade during peak sun hours'
            ],
            'Culture': [
                'Dress modestly when visiting religious or cultural sites',
                'Ask permission before photographing locals',
                'Support local artisans by purchasing authentic crafts'
            ],
            'Adventure': [
                'Book adventure activities with certified operators',
                'Bring appropriate gear and equipment',
                'Follow safety guidelines and respect nature'
            ],
            'Nature': [
                'Follow "leave no trace" principles',
                'Maintain safe distance from wildlife',
                'Hire local guides to support the community'
            ],
            'Food': [
                'Try local street food from busy vendors',
                'Take a cooking class to learn traditional recipes',
                'Be adventurous but mindful of food allergies'
            ]
        }
        
        # Select general tips
        selected_tips = random.sample(tips['general'], 3)
        
        # Add activity-specific tips
        for activity in activities[:2]:  # Limit to 2 activities
            if activity in tips:
                selected_tips.extend(random.sample(tips[activity], 2))
        
        return {
            'destination': destination_name,
            'tips': selected_tips[:7],  # Return up to 7 tips
            'best_time_to_visit': ExternalAPIService._get_best_time(destination_name),
            'local_currency': ExternalAPIService._get_currency(destination_name)
        }
    
    @staticmethod
    def _get_best_time(destination_name):
        """Get best time to visit based on destination"""
        seasonal_guide = {
            'bali': 'April to October (dry season)',
            'reykjavik': 'June to August (summer)',
            'kyoto': 'March to May, September to November',
            'costa rica': 'December to April (dry season)',
            'swiss alps': 'December to March (skiing), June to September (hiking)',
            'santorini': 'April to November',
            'maldives': 'November to April',
            'new zealand': 'December to February (summer)',
            'barcelona': 'May to June, September to October',
            'norway': 'May to September'
        }
        
        for key, value in seasonal_guide.items():
            if key in destination_name.lower():
                return value
        
        return 'Year-round (check seasonal variations)'
    
    @staticmethod
    def _get_currency(destination_name):
        """Get local currency for destination"""
        currencies = {
            'bali': 'Indonesian Rupiah (IDR)',
            'reykjavik': 'Icelandic Króna (ISK)',
            'kyoto': 'Japanese Yen (JPY)',
            'costa rica': 'Costa Rican Colón (CRC)',
            'swiss alps': 'Swiss Franc (CHF)',
            'santorini': 'Euro (EUR)',
            'maldives': 'Maldivian Rufiyaa (MVR)',
            'new zealand': 'New Zealand Dollar (NZD)',
            'barcelona': 'Euro (EUR)',
            'norway': 'Norwegian Krone (NOK)'
        }
        
        for key, value in currencies.items():
            if key in destination_name.lower():
                return value
        
        return 'Check local currency'
    
    @staticmethod
    def calculate_carbon_footprint(destination_name, days, activities):
        """
        Calculate estimated carbon footprint for the trip
        Based on destination, duration, and activities
        """
        # Base carbon per day (kg CO2)
        base_carbon = 15
        
        # Distance factor (mock - based on destination)
        distance_factors = {
            'bali': 2.5,
            'reykjavik': 2.0,
            'kyoto': 2.3,
            'costa rica': 2.2,
            'swiss alps': 1.5,
            'santorini': 1.8,
            'maldives': 2.8,
            'new zealand': 3.0,
            'barcelona': 1.6,
            'norway': 1.7
        }
        
        distance_factor = 2.0  # Default
        for key, value in distance_factors.items():
            if key in destination_name.lower():
                distance_factor = value
                break
        
        # Activity carbon impact
        activity_impact = {
            'Beach': 0.5,
            'Culture': 0.3,
            'Adventure': 0.8,
            'Nature': 0.4,
            'Diving': 1.0,
            'Skiing': 0.9,
            'City': 0.6
        }
        
        activity_carbon = sum([activity_impact.get(act, 0.5) for act in activities])
        
        # Calculate total
        total_carbon = (base_carbon * days * distance_factor) + (activity_carbon * days * 10)
        
        return {
            'destination': destination_name,
            'total_carbon_kg': round(total_carbon, 2),
            'carbon_per_day': round(total_carbon / days, 2),
            'offset_cost_usd': round(total_carbon * 0.015, 2),  # ~$15 per ton
            'trees_to_offset': int(total_carbon / 20),  # ~20kg CO2 per tree per year
            'recommendation': 'Consider carbon offset programs to neutralize your impact'
        }