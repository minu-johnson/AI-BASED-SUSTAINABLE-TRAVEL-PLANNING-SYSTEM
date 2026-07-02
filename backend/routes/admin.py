"""
Admin Routes
Handles dashboard stats, destination management, and crisis simulation
"""

from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from models import User, Destination, Itinerary, SafetyAlert
from services.crisis_reroute import CrisisRerouteSystem

admin_bp = Blueprint('admin', __name__)

# Admin Middleware Check
def admin_required():
    if not current_user.is_authenticated or current_user.role != 'admin':
        return False
    return True

@admin_bp.route('/dashboard', methods=['GET'])
@login_required
def get_dashboard_stats():
    """Get admin dashboard statistics"""
    if not admin_required():
        return jsonify({'error': 'Admin access required'}), 403
        
    users = User.get_all()
    itineraries = Itinerary.get_all()
    destinations = Destination.get_all()
    active_alerts = SafetyAlert.get_active_alerts()
    
    return jsonify({
        'stats': {
            'total_users': len(users),
            'total_itineraries': len(itineraries),
            'total_destinations': len(destinations),
            'active_alerts': len(active_alerts)
        },
        'recent_itineraries': itineraries[:5],
        'alerts': active_alerts
    })

@admin_bp.route('/destinations', methods=['GET', 'POST'])
@login_required
def manage_destinations():
    """Get all destinations or add new one"""
    if not admin_required():
        return jsonify({'error': 'Admin access required'}), 403
        
    if request.method == 'GET':
        dests = Destination.get_all(approved_only=False)
        return jsonify(dests)
        
    if request.method == 'POST':
        data = request.get_json()
        # Admin added destinations are auto-approved
        data['approved'] = True 
        try:
            dest_id = Destination.create(data)
            return jsonify({'message': 'Destination added', 'id': dest_id}), 201
        except Exception as e:
            return jsonify({'error': str(e)}), 400

@admin_bp.route('/destinations/<int:id>/approve', methods=['POST'])
@login_required
def approve_destination(id):
    """Approve a destination"""
    if not admin_required():
        return jsonify({'error': 'Admin access required'}), 403
        
    Destination.update_approval(id, True)
    return jsonify({'message': 'Destination approved'})

@admin_bp.route('/simulate-crisis', methods=['POST'])
@login_required
def simulate_crisis():
    """
    VIVA FEATURE: Trigger a fake crisis to demonstrate Rerouting
    """
    if not admin_required():
        return jsonify({'error': 'Admin access required'}), 403
        
    data = request.get_json()
    dest_id = data.get('destination_id')
    
    if not dest_id:
        return jsonify({'error': 'Destination ID required'}), 400
        
    result = CrisisRerouteSystem.simulate_crisis(dest_id)
    return jsonify(result)

@admin_bp.route('/resolve-crisis', methods=['POST'])
@login_required
def resolve_crisis():
    """Resolve a simulated crisis"""
    if not admin_required():
        return jsonify({'error': 'Admin access required'}), 403
        
    data = request.get_json()
    dest_id = data.get('destination_id')
    
    if not dest_id:
        return jsonify({'error': 'Destination ID required'}), 400
        
    result = CrisisRerouteSystem.resolve_crisis(dest_id)
    return jsonify(result)