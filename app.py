import os
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
import mysql.connector
from mysql.connector import Error
import jwt
import datetime
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
CORS(app)

app.config['SECRET_KEY'] = 'your_super_secret_jwt_key_12345'

# --- MYSQL DATABASE CONFIGURATION ---
db_config = {
    'host': 'localhost',
    'user': 'root',         # Change to your MySQL username
    'password': '123456789', # Change to your MySQL password
    'database': 'vehicle_care_db'
}

def get_db_connection():
    try:
        connection = mysql.connector.connect(**db_config)
        return connection
    except Error as e:
        print(f"Error connecting to MySQL: {e}")
        return None

# --- DATABASE & TABLE AUTO-INITIALIZATION ---
def init_db():
    print("Checking database configuration...")
    # 1. Connect to MySQL server without specifying the database to create it if it doesn't exist
    try:
        temp_conn = mysql.connector.connect(
            host=db_config['host'],
            user=db_config['user'],
            password=db_config['password']
        )
        cursor = temp_conn.cursor()
        cursor.execute(f"CREATE DATABASE IF NOT EXISTS {db_config['database']}")
        print(f"Database '{db_config['database']}' confirmed/created successfully.")
        cursor.close()
        temp_conn.close()
    except Error as e:
        print(f"Critical Error: Could not check/create database: {e}")
        print("Please verify your MySQL server is running, and username/password are correct.")
        return

    # 2. Connect directly to the database to build the tables
    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            # Create users table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS users (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    fullName VARCHAR(100) NOT NULL,
                    email VARCHAR(100) UNIQUE NOT NULL,
                    password VARCHAR(255) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            # Create bookings table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS bookings (
                    id INT AUTO_INCREMENT PRIMARY KEY,
                    fullName VARCHAR(100) NOT NULL,
                    email VARCHAR(100) NOT NULL,
                    phone VARCHAR(20) NOT NULL,
                    vehicle VARCHAR(100) NOT NULL,
                    serviceType VARCHAR(50) NOT NULL,
                    preferredDate DATE NOT NULL,
                    preferredTime VARCHAR(50) NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            """)
            conn.commit()
            print("Database tables initialized and verified.")
        except Error as e:
            print(f"Error generating tables: {e}")
        finally:
            cursor.close()
            conn.close()

# Run initialization on server startup
init_db()

# --- HTML ROUTE ---
@app.route('/')
def home_page():
    return render_template('index.html')

# --- API ENDPOINTS ---

# 1. Sign Up Endpoint
@app.route('/api/signup', methods=['POST'])
def signup():
    data = request.get_json()
    fullName = data.get('fullName')
    email = data.get('email')
    password = data.get('password')

    if not fullName or not email or not password:
        return jsonify({'error': 'Missing required fields'}), 400

    hashed_pw = generate_password_hash(password, method='scrypt')

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor()
        cursor.execute(
            "INSERT INTO users (fullName, email, password) VALUES (%s, %s, %s)",
            (fullName, email, hashed_pw)
        )
        conn.commit()
        return jsonify({'message': 'User registered successfully!'}), 201
    except mysql.connector.Error as err:
        if err.errno == 1062: # Duplicate entry for unique email address
            return jsonify({'error': 'Email address already registered'}), 400
        return jsonify({'error': f'Database error: {err}'}), 500
    finally:
        cursor.close()
        conn.close()

# 2. Login Endpoint
@app.route('/api/login', methods=['POST'])
def login():
    data = request.get_json()
    email = data.get('email')
    password = data.get('password')

    if not email or not password:
        return jsonify({'error': 'Missing email or password'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM users WHERE email = %s", (email,))
    user = cursor.fetchone()
    cursor.close()
    conn.close()

    if user and check_password_hash(user['password'], password):
        # Generate JWT session token valid for 24 hours
        token = jwt.encode({
            'user_id': user['id'],
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=24)
        }, app.config['SECRET_KEY'], algorithm='HS256')
        
        return jsonify({'token': token, 'message': 'Login successful'}), 200
    else:
        return jsonify({'error': 'Invalid email or password'}), 401

# 3. Create Booking Endpoint
@app.route('/api/bookings', methods=['POST'])
def create_booking():
    data = request.get_json()
    
    fullName = data.get('fullName')
    email = data.get('email')
    phone = data.get('phone')
    vehicle = data.get('vehicle')
    serviceType = data.get('serviceType')
    preferredDate = data.get('preferredDate')
    preferredTime = data.get('preferredTime')

    if not all([fullName, email, phone, vehicle, serviceType, preferredDate, preferredTime]):
        return jsonify({'error': 'All booking fields are required'}), 400

    conn = get_db_connection()
    if not conn:
        return jsonify({'error': 'Database connection failed'}), 500

    try:
        cursor = conn.cursor()
        cursor.execute(
            """INSERT INTO bookings 
               (fullName, email, phone, vehicle, serviceType, preferredDate, preferredTime) 
               VALUES (%s, %s, %s, %s, %s, %s, %s)""",
            (fullName, email, phone, vehicle, serviceType, preferredDate, preferredTime)
        )
        conn.commit()
        return jsonify({'message': 'Booking registered successfully!'}), 201
    except mysql.connector.Error as err:
        return jsonify({'error': f'Database error: {err}'}), 500
    finally:
        cursor.close()
        conn.close()

if __name__ == '__main__':
    app.run(debug=True, port=5000)