"""
Database models for EcoVoyage application
Defines User, Destination, Itinerary, Preference, and TravelHistory models
"""

import sqlite3
import json
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash
from config import Config

class Database:
    """Database connection and initialization"""
    
    @staticmethod
    def get_connection():
        """Get database connection"""
        import os
        db_dir = os.path.dirname(Config.DATABASE_PATH)
        if not os.path.exists(db_dir):
            os.makedirs(db_dir)
        
        conn = sqlite3.connect(Config.DATABASE_PATH)
        conn.row_factory = sqlite3.Row
        return conn
    
    @staticmethod
    def init_db():
        """Initialize database with tables"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        # Users table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                email TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'user',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_login TIMESTAMP
            )
        ''')
        
        # Destinations table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS destinations (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                category TEXT NOT NULL,
                climate TEXT NOT NULL,
                avg_budget REAL NOT NULL,
                activities TEXT NOT NULL,
                eco_score INTEGER NOT NULL,
                safety_score INTEGER NOT NULL,
                description TEXT,
                carbon_offset TEXT,
                renewable_energy INTEGER,
                approved BOOLEAN DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Preferences table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS preferences (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                budget_min REAL,
                budget_max REAL,
                preferred_climate TEXT,
                preferred_activities TEXT,
                eco_priority INTEGER DEFAULT 50,
                safety_level INTEGER DEFAULT 70,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE
            )
        ''')
        
        # Itineraries table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS itineraries (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                destination_id INTEGER NOT NULL,
                start_date DATE NOT NULL,
                end_date DATE NOT NULL,
                total_budget REAL NOT NULL,
                status TEXT DEFAULT 'planned',
                eco_score INTEGER,
                safety_score INTEGER,
                activities TEXT,
                daily_plan TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (destination_id) REFERENCES destinations(id)
            )
        ''')
        
        # Travel History table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS travel_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                itinerary_id INTEGER NOT NULL,
                destination_name TEXT NOT NULL,
                travel_date DATE NOT NULL,
                rating INTEGER,
                review TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
                FOREIGN KEY (itinerary_id) REFERENCES itineraries(id)
            )
        ''')
        
        # Safety Alerts table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS safety_alerts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                destination_id INTEGER NOT NULL,
                alert_type TEXT NOT NULL,
                severity TEXT NOT NULL,
                message TEXT NOT NULL,
                active BOOLEAN DEFAULT 1,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (destination_id) REFERENCES destinations(id)
            )
        ''')
        
        conn.commit()
        conn.close()
        print("✅ Database initialized successfully!")
    
    @staticmethod
    def seed_data():
        """Seed initial data"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        # Create admin user (username: admin, password: admin123)
        try:
            admin_hash = generate_password_hash('admin123')
            cursor.execute('''
                INSERT INTO users (username, email, password_hash, role)
                VALUES (?, ?, ?, ?)
            ''', ('admin', 'admin@ecovoyage.com', admin_hash, 'admin'))
            print("✅ Admin user created (username: admin, password: admin123)")
        except sqlite3.IntegrityError:
            print("ℹ️  Admin user already exists")
        
        # Seed destinations
        for dest in Config.SEED_DESTINATIONS:
            try:
                cursor.execute('''
                    INSERT INTO destinations 
                    (name, category, climate, avg_budget, activities, eco_score, 
                     safety_score, description, carbon_offset, renewable_energy, approved)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                ''', (
                    dest['name'],
                    dest['category'],
                    dest['climate'],
                    dest['avg_budget'],
                    json.dumps(dest['activities']),
                    dest['eco_score'],
                    dest['safety_score'],
                    dest['description'],
                    dest['carbon_offset'],
                    dest['renewable_energy'],
                    dest['approved']
                ))
            except sqlite3.IntegrityError:
                pass  # Destination already exists
        
        conn.commit()
        conn.close()
        print("✅ Seed data inserted successfully!")


class User:
    """User model for authentication and user management"""
    
    @staticmethod
    def create(username, email, password, role='user'):
        """Create a new user"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        password_hash = generate_password_hash(password)
        
        try:
            cursor.execute('''
                INSERT INTO users (username, email, password_hash, role)
                VALUES (?, ?, ?, ?)
            ''', (username, email, password_hash, role))
            conn.commit()
            user_id = cursor.lastrowid
            conn.close()
            return user_id
        except sqlite3.IntegrityError as e:
            conn.close()
            raise ValueError("Username or email already exists")
    
    @staticmethod
    def get_by_id(user_id):
        """Get user by ID"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE id = ?', (user_id,))
        user = cursor.fetchone()
        conn.close()
        return dict(user) if user else None
    
    @staticmethod
    def get_by_username(username):
        """Get user by username"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM users WHERE username = ?', (username,))
        user = cursor.fetchone()
        conn.close()
        return dict(user) if user else None
    
    @staticmethod
    def verify_password(username, password):
        """Verify user password"""
        user = User.get_by_username(username)
        if user and check_password_hash(user['password_hash'], password):
            return user
        return None
    
    @staticmethod
    def update_last_login(user_id):
        """Update last login timestamp"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE users SET last_login = CURRENT_TIMESTAMP WHERE id = ?
        ''', (user_id,))
        conn.commit()
        conn.close()
    
    @staticmethod
    def get_all():
        """Get all users"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT id, username, email, role, created_at, last_login FROM users')
        users = cursor.fetchall()
        conn.close()
        return [dict(user) for user in users]


class Destination:
    """Destination model for travel locations"""
    
    @staticmethod
    def create(data):
        """Create a new destination"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO destinations 
            (name, category, climate, avg_budget, activities, eco_score, 
             safety_score, description, carbon_offset, renewable_energy, approved)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['name'],
            data['category'],
            data['climate'],
            data['avg_budget'],
            json.dumps(data['activities']),
            data['eco_score'],
            data['safety_score'],
            data.get('description', ''),
            data.get('carbon_offset', 'Medium'),
            data.get('renewable_energy', 50),
            data.get('approved', False)
        ))
        
        conn.commit()
        dest_id = cursor.lastrowid
        conn.close()
        return dest_id
    
    @staticmethod
    def get_all(approved_only=False):
        """Get all destinations"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        if approved_only:
            cursor.execute('SELECT * FROM destinations WHERE approved = 1')
        else:
            cursor.execute('SELECT * FROM destinations')
        
        destinations = cursor.fetchall()
        conn.close()
        
        result = []
        for dest in destinations:
            dest_dict = dict(dest)
            dest_dict['activities'] = json.loads(dest_dict['activities'])
            result.append(dest_dict)
        
        return result
    
    @staticmethod
    def get_by_id(dest_id):
        """Get destination by ID"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM destinations WHERE id = ?', (dest_id,))
        dest = cursor.fetchone()
        conn.close()
        
        if dest:
            dest_dict = dict(dest)
            dest_dict['activities'] = json.loads(dest_dict['activities'])
            return dest_dict
        return None
    
    @staticmethod
    def update_approval(dest_id, approved):
        """Update destination approval status"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE destinations SET approved = ? WHERE id = ?
        ''', (approved, dest_id))
        conn.commit()
        conn.close()
    
    @staticmethod
    def update_safety_score(dest_id, safety_score):
        """Update destination safety score"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE destinations SET safety_score = ? WHERE id = ?
        ''', (safety_score, dest_id))
        conn.commit()
        conn.close()


class Preference:
    """User preference model"""
    
    @staticmethod
    def create_or_update(user_id, data):
        """Create or update user preferences"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        # Check if preferences exist
        cursor.execute('SELECT id FROM preferences WHERE user_id = ?', (user_id,))
        existing = cursor.fetchone()
        
        if existing:
            # Update existing preferences
            cursor.execute('''
                UPDATE preferences 
                SET budget_min = ?, budget_max = ?, preferred_climate = ?,
                    preferred_activities = ?, eco_priority = ?, safety_level = ?,
                    updated_at = CURRENT_TIMESTAMP
                WHERE user_id = ?
            ''', (
                data.get('budget_min'),
                data.get('budget_max'),
                data.get('preferred_climate'),
                json.dumps(data.get('preferred_activities', [])),
                data.get('eco_priority', 50),
                data.get('safety_level', 70),
                user_id
            ))
        else:
            # Create new preferences
            cursor.execute('''
                INSERT INTO preferences 
                (user_id, budget_min, budget_max, preferred_climate,
                 preferred_activities, eco_priority, safety_level)
                VALUES (?, ?, ?, ?, ?, ?, ?)
            ''', (
                user_id,
                data.get('budget_min'),
                data.get('budget_max'),
                data.get('preferred_climate'),
                json.dumps(data.get('preferred_activities', [])),
                data.get('eco_priority', 50),
                data.get('safety_level', 70)
            ))
        
        conn.commit()
        conn.close()
    
    @staticmethod
    def get_by_user(user_id):
        """Get user preferences"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        cursor.execute('SELECT * FROM preferences WHERE user_id = ?', (user_id,))
        pref = cursor.fetchone()
        conn.close()
        
        if pref:
            pref_dict = dict(pref)
            pref_dict['preferred_activities'] = json.loads(pref_dict['preferred_activities'])
            return pref_dict
        return None


class Itinerary:
    """Itinerary model for travel plans"""
    
    @staticmethod
    def create(data):
        """Create a new itinerary"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO itineraries 
            (user_id, destination_id, start_date, end_date, total_budget,
             status, eco_score, safety_score, activities, daily_plan)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            data['user_id'],
            data['destination_id'],
            data['start_date'],
            data['end_date'],
            data['total_budget'],
            data.get('status', 'planned'),
            data.get('eco_score'),
            data.get('safety_score'),
            json.dumps(data.get('activities', [])),
            json.dumps(data.get('daily_plan', []))
        ))
        
        conn.commit()
        itinerary_id = cursor.lastrowid
        conn.close()
        return itinerary_id
    
    @staticmethod
    def get_by_user(user_id):
        """Get all itineraries for a user"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT i.*, d.name as destination_name, d.category, d.climate
            FROM itineraries i
            JOIN destinations d ON i.destination_id = d.id
            WHERE i.user_id = ?
            ORDER BY i.created_at DESC
        ''', (user_id,))
        itineraries = cursor.fetchall()
        conn.close()
        
        result = []
        for itin in itineraries:
            itin_dict = dict(itin)
            itin_dict['activities'] = json.loads(itin_dict['activities'])
            itin_dict['daily_plan'] = json.loads(itin_dict['daily_plan'])
            result.append(itin_dict)
        
        return result
    
    @staticmethod
    def get_all():
        """Get all itineraries"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT i.*, d.name as destination_name, u.username
            FROM itineraries i
            JOIN destinations d ON i.destination_id = d.id
            JOIN users u ON i.user_id = u.id
            ORDER BY i.created_at DESC
        ''')
        itineraries = cursor.fetchall()
        conn.close()
        return [dict(itin) for itin in itineraries]
    
    @staticmethod
    def check_duplicate(user_id, destination_id, start_date):
        """Check if itinerary already exists"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id FROM itineraries 
            WHERE user_id = ? AND destination_id = ? AND start_date = ?
        ''', (user_id, destination_id, start_date))
        result = cursor.fetchone()
        conn.close()
        return result is not None


class TravelHistory:
    """Travel history model"""
    
    @staticmethod
    def create(data):
        """Create travel history entry"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO travel_history 
            (user_id, itinerary_id, destination_name, travel_date, rating, review)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            data['user_id'],
            data['itinerary_id'],
            data['destination_name'],
            data['travel_date'],
            data.get('rating'),
            data.get('review')
        ))
        
        conn.commit()
        conn.close()
    
    @staticmethod
    def get_by_user(user_id):
        """Get travel history for a user"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM travel_history 
            WHERE user_id = ?
            ORDER BY travel_date DESC
        ''', (user_id,))
        history = cursor.fetchall()
        conn.close()
        return [dict(h) for h in history]


class SafetyAlert:
    """Safety alert model"""
    
    @staticmethod
    def create(dest_id, alert_type, severity, message):
        """Create safety alert"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO safety_alerts 
            (destination_id, alert_type, severity, message, active)
            VALUES (?, ?, ?, ?, 1)
        ''', (dest_id, alert_type, severity, message))
        
        conn.commit()
        conn.close()
    
    @staticmethod
    def get_active_alerts():
        """Get all active safety alerts"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT sa.*, d.name as destination_name
            FROM safety_alerts sa
            JOIN destinations d ON sa.destination_id = d.id
            WHERE sa.active = 1
            ORDER BY sa.created_at DESC
        ''')
        alerts = cursor.fetchall()
        conn.close()
        return [dict(alert) for alert in alerts]
    
    @staticmethod
    def get_by_destination(dest_id):
        """Get alerts for a destination"""
        conn = Database.get_connection()
        cursor = conn.cursor()
        cursor.execute('''
            SELECT * FROM safety_alerts 
            WHERE destination_id = ? AND active = 1
        ''', (dest_id,))
        alerts = cursor.fetchall()
        conn.close()
        return [dict(alert) for alert in alerts]