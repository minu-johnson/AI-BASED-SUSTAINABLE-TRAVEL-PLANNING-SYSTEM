"""
User Routes
Handles public content (Home), planning, and dashboards
"""

from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from models import Itinerary, Destination, Preference, TravelHistory
from services.recommendation import RecommendationEngine
from services.crisis_reroute import CrisisRerouteSystem
from services.api_service import ExternalAPIService
from utils.validators import Validator, ItineraryValidator, PreferenceValidator

user_bp = Blueprint('user', __name__)

# --- PUBLIC ROUTES (No Login Required) ---

@user_bp.route('/destinations/public', methods=['GET'])
def get_public_destinations():
    """
    Get top destinations for the Home Page (Guest View)
    """
    dests = Destination.get_all(approved_only=True)
    
    # Sort by eco_score to show "Sustainable" choices first
    dests.sort(key=lambda x: x['eco_score'], reverse=True)
    
    # Return top 6 for the landing page
    return jsonify(dests[:6])

@user_bp.route('/destination/<int:id>', methods=['GET'])
def get_destination_details(id):
    """Get specific destination details (Public)"""
    dest = Destination.get_by_id(id)
    if not dest:
        return jsonify({'error': 'Destination not found'}), 404
        
    # Enrich with weather data (Mock)
    weather = ExternalAPIService.get_weather_data(dest['name'])
    dest['weather'] = weather
    
    return jsonify(dest)

# --- PROTECTED ROUTES (Login Required) ---

@user_bp.route('/dashboard', methods=['GET'])
@login_required
def user_dashboard():
    """Get user dashboard data"""
    user_id = current_user.id
    
    # Get active itineraries
    itineraries = Itinerary.get_by_user(user_id)
    
    # Check for safety alerts on active trips
    alerts = []
    for itin in itineraries:
        status = CrisisRerouteSystem.check_itinerary_safety(itin['id'])
        if status.get('status') == 'warning':
            alerts.append({
                'itinerary_id': itin['id'],
                'destination': itin['destination_name'],
                'alert': status
            })
            
    # Get travel history
    history = TravelHistory.get_by_user(user_id)
    
    return jsonify({
        'itineraries': itineraries,
        'alerts': alerts,
        'history': history
    })

@user_bp.route('/preferences', methods=['GET', 'POST'])
@login_required
def manage_preferences():
    """Get or update user preferences"""
    user_id = current_user.id
    
    if request.method == 'GET':
        prefs = Preference.get_by_user(user_id)
        return jsonify(prefs or {})
        
    if request.method == 'POST':
        data = request.get_json()
        valid, msg = PreferenceValidator.validate_preference_data(data)
        if not valid:
            return jsonify({'error': msg}), 400
            
        Preference.create_or_update(user_id, data)
        return jsonify({'message': 'Preferences saved'})

@user_bp.route('/recommendations', methods=['GET'])
@login_required
def get_recommendations():
    """Get AI-based recommendations based on saved preferences"""
    user_id = current_user.id
    recs = RecommendationEngine.get_recommendations(user_id)
    return jsonify(recs)

@user_bp.route('/itinerary', methods=['POST'])
@login_required
def create_itinerary():
    """Create a new itinerary"""
    data = request.get_json()
    data['user_id'] = current_user.id
    
    # Validate
    valid, msg = ItineraryValidator.validate_itinerary_data(data)
    if not valid:
        return jsonify({'error': msg}), 400
        
    # Check duplicate
    if Itinerary.check_duplicate(data['user_id'], data['destination_id'], data['start_date']):
        return jsonify({'error': 'You already have a trip planned for this date and location'}), 409
    
    # Calculate Eco Score dynamically
    dest = Destination.get_by_id(data['destination_id'])
    data['eco_score'] = RecommendationEngine.calculate_eco_score(dest, data)
    data['safety_score'] = dest['safety_score']
    
    try:
        itin_id = Itinerary.create(data)
        return jsonify({'message': 'Itinerary created successfully', 'id': itin_id}), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@user_bp.route('/itinerary/<int:id>/budget', methods=['GET'])
@login_required
def get_budget_breakdown(id):
    """Get optimized budget breakdown for an itinerary"""
    conn = Itinerary.get_by_user(current_user.id) # Reusing existing query logic safely
    # Logic to find specific itinerary in list
    itinerary = next((i for i in conn if i['id'] == id), None)
    
    if not itinerary:
        return jsonify({'error': 'Itinerary not found'}), 404
        
    dest = Destination.get_by_id(itinerary['destination_id'])
    
    # Calculate days
    from datetime import datetime
    start = datetime.strptime(itinerary['start_date'], '%Y-%m-%d')
    end = datetime.strptime(itinerary['end_date'], '%Y-%m-%d')
    days = (end - start).days
    
    breakdown = RecommendationEngine.optimize_itinerary_budget(
        dest, itinerary['total_budget'], max(1, days)
    )
    
    return jsonify(breakdown)