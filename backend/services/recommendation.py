"""
AI-Based Recommendation Engine for EcoVoyage
Uses rule-based logic and similarity scoring to recommend destinations
"""

import math
from models import Destination, Preference
from config import Config

class RecommendationEngine:
    """AI recommendation engine for destination matching"""
    
    @staticmethod
    def get_recommendations(user_id, limit=5):
        """
        Get personalized destination recommendations for a user
        Uses preference-based filtering and similarity scoring
        """
        # Get user preferences
        preferences = Preference.get_by_user(user_id)
        
        # Get all approved destinations
        destinations = Destination.get_all(approved_only=True)
        
        if not preferences:
            # Return top destinations by eco-score if no preferences
            destinations.sort(key=lambda x: x['eco_score'], reverse=True)
            return destinations[:limit]
        
        # Score each destination
        scored_destinations = []
        for dest in destinations:
            score = RecommendationEngine._calculate_match_score(dest, preferences)
            scored_destinations.append({
                'destination': dest,
                'match_score': score,
                'match_reasons': RecommendationEngine._get_match_reasons(dest, preferences)
            })
        
        # Sort by score
        scored_destinations.sort(key=lambda x: x['match_score'], reverse=True)
        
        return scored_destinations[:limit]
    
    @staticmethod
    def _calculate_match_score(destination, preferences):
        """
        Calculate how well a destination matches user preferences
        Returns a score from 0-100
        """
        score = 0
        max_score = 0
        
        # Budget matching (weight: 25)
        budget_weight = 25
        max_score += budget_weight
        if preferences['budget_min'] and preferences['budget_max']:
            dest_budget = destination['avg_budget']
            budget_min = preferences['budget_min']
            budget_max = preferences['budget_max']
            
            if budget_min <= dest_budget <= budget_max:
                # Perfect match
                score += budget_weight
            else:
                # Partial match based on proximity
                if dest_budget < budget_min:
                    proximity = 1 - min((budget_min - dest_budget) / budget_min, 1)
                else:
                    proximity = 1 - min((dest_budget - budget_max) / budget_max, 1)
                score += budget_weight * proximity
        
        # Climate matching (weight: 20)
        climate_weight = 20
        max_score += climate_weight
        if preferences['preferred_climate']:
            if preferences['preferred_climate'] == 'Any':
                score += climate_weight
            elif destination['climate'] == preferences['preferred_climate']:
                score += climate_weight
            else:
                # Partial match for similar climates
                similar_climates = {
                    'Tropical': ['Mediterranean'],
                    'Mediterranean': ['Tropical', 'Temperate'],
                    'Temperate': ['Mediterranean', 'Cold'],
                    'Cold': ['Temperate']
                }
                if destination['climate'] in similar_climates.get(preferences['preferred_climate'], []):
                    score += climate_weight * 0.5
        
        # Activities matching (weight: 25)
        activities_weight = 25
        max_score += activities_weight
        if preferences['preferred_activities']:
            user_activities = set(preferences['preferred_activities'])
            dest_activities = set(destination['activities'])
            
            if user_activities and dest_activities:
                # Calculate Jaccard similarity
                intersection = len(user_activities & dest_activities)
                union = len(user_activities | dest_activities)
                similarity = intersection / union if union > 0 else 0
                score += activities_weight * similarity
        
        # Eco-score matching (weight: 20)
        eco_weight = 20
        max_score += eco_weight
        if preferences['eco_priority']:
            eco_priority = preferences['eco_priority']
            dest_eco = destination['eco_score']
            
            # Higher eco priority means higher eco score requirement
            if eco_priority >= 70:
                # High eco priority: reward high eco scores
                if dest_eco >= 85:
                    score += eco_weight
                elif dest_eco >= 70:
                    score += eco_weight * 0.7
                else:
                    score += eco_weight * 0.3
            elif eco_priority >= 40:
                # Medium eco priority: accept moderate eco scores
                if dest_eco >= 70:
                    score += eco_weight
                elif dest_eco >= 50:
                    score += eco_weight * 0.8
                else:
                    score += eco_weight * 0.5
            else:
                # Low eco priority: eco score less important
                score += eco_weight * (dest_eco / 100)
        
        # Safety matching (weight: 10)
        safety_weight = 10
        max_score += safety_weight
        if preferences['safety_level']:
            safety_requirement = preferences['safety_level']
            dest_safety = destination['safety_score']
            
            if dest_safety >= safety_requirement:
                score += safety_weight
            else:
                # Penalty for not meeting safety requirement
                penalty = (safety_requirement - dest_safety) / 100
                score += safety_weight * (1 - penalty)
        
        # Normalize to 0-100
        final_score = (score / max_score * 100) if max_score > 0 else 0
        
        return round(final_score, 2)
    
    @staticmethod
    def _get_match_reasons(destination, preferences):
        """
        Generate human-readable reasons for the match
        """
        reasons = []
        
        # Budget check
        if preferences['budget_min'] and preferences['budget_max']:
            dest_budget = destination['avg_budget']
            if preferences['budget_min'] <= dest_budget <= preferences['budget_max']:
                reasons.append(f"Within your budget (${dest_budget:.0f})")
        
        # Climate check
        if preferences['preferred_climate']:
            if destination['climate'] == preferences['preferred_climate'] or preferences['preferred_climate'] == 'Any':
                reasons.append(f"Perfect {destination['climate']} climate")
        
        # Activities check
        if preferences['preferred_activities']:
            matched_activities = set(preferences['preferred_activities']) & set(destination['activities'])
            if matched_activities:
                reasons.append(f"Offers {', '.join(list(matched_activities)[:3])}")
        
        # Eco score
        if preferences['eco_priority'] and preferences['eco_priority'] >= 70:
            if destination['eco_score'] >= 85:
                reasons.append(f"Excellent eco-score ({destination['eco_score']}/100)")
        
        # Safety
        if preferences['safety_level']:
            if destination['safety_score'] >= preferences['safety_level']:
                reasons.append(f"High safety rating ({destination['safety_score']}/100)")
        
        return reasons[:4]  # Return top 4 reasons
    
    @staticmethod
    def find_similar_destinations(destination_id, limit=3, exclude_unsafe=True):
        """
        Find destinations similar to the given destination
        Used for crisis rerouting and alternative suggestions
        """
        # Get the reference destination
        reference = Destination.get_by_id(destination_id)
        if not reference:
            return []
        
        # Get all approved destinations
        all_destinations = Destination.get_all(approved_only=True)
        
        # Remove the reference destination itself
        all_destinations = [d for d in all_destinations if d['id'] != destination_id]
        
        # Filter unsafe destinations if required
        if exclude_unsafe:
            all_destinations = [d for d in all_destinations 
                               if d['safety_score'] >= Config.SAFETY_THRESHOLD]
        
        # Calculate similarity scores
        similarities = []
        for dest in all_destinations:
            similarity = RecommendationEngine._calculate_similarity(reference, dest)
            similarities.append({
                'destination': dest,
                'similarity_score': similarity,
                'similarity_reasons': RecommendationEngine._get_similarity_reasons(reference, dest)
            })
        
        # Sort by similarity
        similarities.sort(key=lambda x: x['similarity_score'], reverse=True)
        
        return similarities[:limit]
    
    @staticmethod
    def _calculate_similarity(dest1, dest2):
        """
        Calculate similarity between two destinations
        Uses multiple factors: category, climate, activities, budget, eco-score
        """
        similarity = 0
        
        # Category similarity (weight: 25%)
        if dest1['category'] == dest2['category']:
            similarity += 0.25
        
        # Climate similarity (weight: 20%)
        if dest1['climate'] == dest2['climate']:
            similarity += 0.20
        else:
            # Partial similarity for related climates
            similar_climates = {
                'Tropical': ['Mediterranean'],
                'Mediterranean': ['Tropical', 'Temperate'],
                'Temperate': ['Mediterranean', 'Cold'],
                'Cold': ['Temperate']
            }
            if dest2['climate'] in similar_climates.get(dest1['climate'], []):
                similarity += 0.10
        
        # Activities similarity (weight: 30%)
        activities1 = set(dest1['activities'])
        activities2 = set(dest2['activities'])
        
        if activities1 and activities2:
            intersection = len(activities1 & activities2)
            union = len(activities1 | activities2)
            jaccard = intersection / union if union > 0 else 0
            similarity += 0.30 * jaccard
        
        # Budget similarity (weight: 15%)
        budget_diff = abs(dest1['avg_budget'] - dest2['avg_budget'])
        max_budget = max(dest1['avg_budget'], dest2['avg_budget'])
        budget_similarity = 1 - min(budget_diff / max_budget, 1) if max_budget > 0 else 0
        similarity += 0.15 * budget_similarity
        
        # Eco-score similarity (weight: 10%)
        eco_diff = abs(dest1['eco_score'] - dest2['eco_score'])
        eco_similarity = 1 - (eco_diff / 100)
        similarity += 0.10 * eco_similarity
        
        return round(similarity, 3)
    
    @staticmethod
    def _get_similarity_reasons(dest1, dest2):
        """
        Generate reasons why destinations are similar
        """
        reasons = []
        
        if dest1['category'] == dest2['category']:
            reasons.append(f"Same category ({dest1['category']})")
        
        if dest1['climate'] == dest2['climate']:
            reasons.append(f"Similar {dest1['climate']} climate")
        
        common_activities = set(dest1['activities']) & set(dest2['activities'])
        if common_activities:
            reasons.append(f"Shared activities: {', '.join(list(common_activities)[:3])}")
        
        budget_diff_pct = abs(dest1['avg_budget'] - dest2['avg_budget']) / dest1['avg_budget'] * 100
        if budget_diff_pct < 30:
            reasons.append("Comparable budget range")
        
        eco_diff = abs(dest1['eco_score'] - dest2['eco_score'])
        if eco_diff < 15:
            reasons.append(f"Similar sustainability ({dest2['eco_score']}/100)")
        
        return reasons[:4]
    
    @staticmethod
    def optimize_itinerary_budget(destination, total_budget, num_days):
        """
        Optimize and breakdown budget for the itinerary
        Returns budget allocation for different categories
        """
        # Standard budget allocation percentages
        allocation = {
            'accommodation': 0.35,
            'food': 0.25,
            'activities': 0.20,
            'transportation': 0.15,
            'miscellaneous': 0.05
        }
        
        # Adjust based on destination category
        category_adjustments = {
            'Beach': {'accommodation': 0.40, 'activities': 0.15},
            'City': {'food': 0.30, 'transportation': 0.20, 'accommodation': 0.30},
            'Nature': {'activities': 0.25, 'accommodation': 0.30},
            'Mountain': {'activities': 0.25, 'accommodation': 0.35}
        }
        
        if destination['category'] in category_adjustments:
            for key, value in category_adjustments[destination['category']].items():
                allocation[key] = value
        
        # Calculate daily and total allocations
        daily_budget = total_budget / num_days
        budget_breakdown = {
            'total_budget': total_budget,
            'daily_budget': round(daily_budget, 2),
            'num_days': num_days,
            'breakdown': {}
        }
        
        for category, percentage in allocation.items():
            total_amount = total_budget * percentage
            daily_amount = daily_budget * percentage
            
            budget_breakdown['breakdown'][category] = {
                'percentage': int(percentage * 100),
                'total': round(total_amount, 2),
                'per_day': round(daily_amount, 2)
            }
        
        # Add recommendations
        budget_breakdown['recommendations'] = RecommendationEngine._get_budget_tips(
            destination, daily_budget
        )
        
        return budget_breakdown
    
    @staticmethod
    def _get_budget_tips(destination, daily_budget):
        """
        Generate budget optimization tips
        """
        tips = []
        
        if daily_budget < 100:
            tips.append("Consider hostels or budget accommodations")
            tips.append("Eat at local markets and street vendors")
            tips.append("Use public transportation")
        elif daily_budget < 200:
            tips.append("Mix budget and mid-range accommodations")
            tips.append("Try local restaurants for authentic experiences")
            tips.append("Book activities in advance for discounts")
        else:
            tips.append("Enjoy premium accommodations and experiences")
            tips.append("Try fine dining at local restaurants")
            tips.append("Consider private tours and exclusive activities")
        
        # Destination-specific tips
        category_tips = {
            'Beach': ["Book water activities packages for better rates"],
            'City': ["Get city tourist cards for free attractions and transport"],
            'Nature': ["Pack your own snacks for day trips"],
            'Cultural': ["Many museums offer free entry on certain days"]
        }
        
        if destination['category'] in category_tips:
            tips.extend(category_tips[destination['category']])
        
        return tips[:5]
    
    @staticmethod
    def calculate_eco_score(destination, itinerary_data):
        """
        Calculate overall eco-score for an itinerary
        Considers destination eco-score, activities, and duration
        """
        base_score = destination['eco_score']
        
        # Activity impact
        eco_friendly_activities = ['Nature', 'Hiking', 'Culture', 'Wellness']
        high_impact_activities = ['Diving', 'Skiing', 'Adventure']
        
        activities = itinerary_data.get('activities', [])
        activity_modifier = 0
        
        for activity in activities:
            if activity in eco_friendly_activities:
                activity_modifier += 2
            elif activity in high_impact_activities:
                activity_modifier -= 1
        
        # Duration impact (longer stays = better for local economy)
        num_days = itinerary_data.get('num_days', 7)
        if num_days >= 14:
            duration_modifier = 5
        elif num_days >= 7:
            duration_modifier = 3
        else:
            duration_modifier = 0
        
        # Calculate final score
        final_score = base_score + activity_modifier + duration_modifier
        final_score = max(0, min(100, final_score))  # Clamp between 0-100
        
        return int(final_score)