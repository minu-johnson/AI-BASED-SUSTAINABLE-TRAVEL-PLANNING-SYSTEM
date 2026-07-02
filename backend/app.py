"""
EcoVoyage Main Application Entry Point
Initializes Flask, Database, Authentication, and Routes
"""

from flask import Flask, jsonify, request
from flask_cors import CORS
from flask_login import LoginManager
from dotenv import load_dotenv
import os

# Import config and models
from config import config
from models import Database, User

# Import blueprints
from routes.auth import auth_bp
from routes.admin import admin_bp
from routes.user import user_bp
from routes.crisis import crisis_bp
from flask_cors import CORS

# Import necessary modules
from services.crisis_reroute import CrisisRerouteService
from services.safety_logistics import SafetyLogisticsService
from services.budget_optimization import BudgetOptimizationService
from services.sustainability import SustainabilityService
from services.authenticity_checker import AuthenticityCheckerService

# Initialize services
crisis_reroute_service = CrisisRerouteService()
safety_logistics_service = SafetyLogisticsService()
budget_optimization_service = BudgetOptimizationService()
sustainability_service = SustainabilityService()
authenticity_checker_service = AuthenticityCheckerService()

def create_app(config_name='default'):
    
    """Application factory function"""
    app = Flask(__name__)
    
    # Load configuration
    app.config.from_object(config[config_name])
    
    # Initialize CORS (Allow Frontend to communicate)
    CORS(app)
    app.register_blueprint(auth_bp, url_prefix='/api/auth')

    # Initialize Flask-Login
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'
    
    @login_manager.user_loader
    def load_user(user_id):
        user_data = User.get_by_id(int(user_id))
        if user_data:
            # Flask-Login expects a User object, but we are using dicts with SQLite directly
            # We create a simple wrapper class for the session
            from flask_login import UserMixin
            class UserWrapper(UserMixin):
                def __init__(self, data):
                    self.id = data['id']
                    self.username = data['username']
                    self.role = data['role']
            return UserWrapper(user_data)
        return None

    @login_manager.unauthorized_handler
    def unauthorized():
        return jsonify({'error': 'Authentication required'}), 401

    # Initialize Database and Seed Data
    with app.app_context():
        if not os.path.exists(app.config['DATABASE_PATH']):
            print("🆕 Creating new database...")
            Database.init_db()
            Database.seed_data()
        else:
            print("✅ Database exists.")

    # Register Blueprint

    app.register_blueprint(crisis_bp, url_prefix='/api/crisis')

    # Define routes for new features
    @app.route('/reroute', methods=['POST'])
    def reroute():
        data = request.json
        return crisis_reroute_service.suggest_alternative(data)

    @app.route('/safety', methods=['GET'])
    def safety():
        data = request.args
        return safety_logistics_service.get_safety_data(data)

    @app.route('/optimize-budget', methods=['POST'])
    def optimize_budget():
        data = request.json
        return budget_optimization_service.optimize(data)

    @app.route('/sustainability', methods=['GET'])
    def sustainability():
        data = request.args
        return sustainability_service.get_sustainability_score(data)

    @app.route('/check-authenticity', methods=['POST'])
    def check_authenticity():
        data = request.json
        return authenticity_checker_service.check(data)

    # Global Error Handlers
    @app.errorhandler(404)
    def not_found(e):
        return jsonify({'error': 'Resource not found'}), 404

    @app.errorhandler(500)
    def server_error(e):
        return jsonify({'error': 'Internal server error', 'details': str(e)}), 500

    @app.route('/health')
    def health_check():
        return jsonify({'status': 'healthy', 'service': 'EcoVoyage API'})

    return app

if __name__ == '__main__':
    app = create_app(os.getenv('FLASK_CONFIG') or 'default')
    print(f"🚀 EcoVoyage Server running on http://localhost:5000")
    app.run(host='127.0.0.1', port=5000, debug=True)