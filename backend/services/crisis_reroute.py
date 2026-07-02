"""
Crisis Rerouting System for EcoVoyage
Handles real-time safety monitoring and automatic rerouting suggestions
"""

from models import Destination, Itinerary, Database, SafetyAlert
from services.recommendation import RecommendationEngine
from services.api_service import ExternalAPIService
from config import Config
import json

class CrisisRerouteSystem:
    """System for handling travel crises and safety alerts"""
    
    @staticmethod
    def check_itinerary_safety(itinerary_id):
        """
        Check safety status of an active itinerary
        If unsafe, trigger rerouting logic
        """
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        # Get itinerary details
        cursor.execute('SELECT * FROM itineraries WHERE id = ?', (itinerary_id,))
        itinerary = cursor.fetchone()
        
        if not itinerary:
            conn.close()
            return None
            
        itinerary = dict(itinerary)
        dest_id = itinerary['destination_id']
        
        # Get real-time safety info
        safety_status = ExternalAPIService.check_destination_safety(dest_id)
        
        conn.close()
        
        if not safety_status:
            return {'status': 'ok', 'message': 'Safety check unavailable'}
            
        # Check if safety score dropped below threshold
        if safety_status['current_score'] < Config.SAFETY_THRESHOLD:
            # Trigger reroute suggestion
            return {
                'status': 'warning',
                'alert_level': 'high',
                'current_score': safety_status['current_score'],
                'message': f"Safety Warning: {safety_status['destination_name']} safety score has dropped.",
                'alerts': safety_status['alerts'],
                'alternatives': CrisisRerouteSystem.suggest_alternatives(itinerary_id)
            }
            
        return {
            'status': 'safe', 
            'current_score': safety_status['current_score'],
            'message': 'Destination is safe'
        }
    
    @staticmethod
    def suggest_alternatives(itinerary_id):
        """
        Suggest alternative destinations for an unsafe itinerary
        Uses similarity matching to find safe replacements
        """
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        # Get original itinerary details
        cursor.execute('SELECT * FROM itineraries WHERE id = ?', (itinerary_id,))
        itinerary = cursor.fetchone()
        
        if not itinerary:
            conn.close()
            return []
            
        itinerary = dict(itinerary)
        original_dest_id = itinerary['destination_id']
        
        # Use Recommendation Engine to find similar but SAFE destinations
        alternatives = RecommendationEngine.find_similar_destinations(
            original_dest_id, 
            limit=3, 
            exclude_unsafe=True
        )
        
        # Enhance with transition details
        for alt in alternatives:
            alt['transition_plan'] = {
                'original_budget': itinerary['total_budget'],
                'new_estimated_budget': alt['destination']['avg_budget'],
                'rerouting_fee': 0,  # Mock fee
                'booking_assistance': 'Available'
            }
            
        conn.close()
        return alternatives

    @staticmethod
    def suggest_alternative(self, data):
        """
        Suggest alternative destinations based on real-time alerts.
        """
        # Placeholder logic for suggesting alternative destinations
        return {"message": "Alternative destination suggested based on real-time alerts."}

    @staticmethod
    def simulate_crisis(destination_id):
        """
        Admin tool to simulate a crisis event for Viva demonstration
        Drastically lowers safety score to trigger rerouting UI
        """
        # Create a mock crisis alert
        SafetyAlert.create(
            destination_id,
            alert_type='Simulated Crisis',
            severity='High',
            message='SIMULATION: Sudden political unrest and travel restriction.'
        )
        
        # Update destination safety score to dangerous level
        Destination.update_safety_score(destination_id, 30)
        
        return {
            'status': 'success',
            'message': 'Crisis simulated. Safety score dropped to 30. Rerouting triggered.'
        }

    @staticmethod
    def resolve_crisis(destination_id):
        """
        Admin tool to resolve a crisis
        Restores safety score
        """
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        # Deactivate alerts
        cursor.execute('UPDATE safety_alerts SET active = 0 WHERE destination_id = ?', (destination_id,))
        
        # Restore safety score to safe level (e.g., 85)
        Destination.update_safety_score(destination_id, 85)
        
        conn.commit()
        conn.close()
        
        return {
            'status': 'success',
            'message': 'Crisis resolved. Safety score restored.'
        }