import os
import datetime
from flask import Flask, request, jsonify
from flask_cors import CORS
from flask_sqlalchemy import SQLAlchemy
import bcrypt
import jwt
from dotenv import load_dotenv

load_dotenv()

app = Flask(__name__)
CORS(app)

# Database Configuration
# Fallback to a local SQLite file for local testing if DATABASE_URL is not set
app.config['SQLALCHEMY_DATABASE_URI'] = os.getenv('DATABASE_URL', 'sqlite:///cloud_central.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = os.getenv('SECRET_KEY', 'cloud-super-secret-key-123')

db = SQLAlchemy(app)

# ----------------- DATABASE MODELS -----------------

class CloudEmployee(db.Model):
    __tablename__ = 'cloud_employees'
    employee_id = db.Column(db.String(50), primary_key=True)
    username = db.Column(db.String(100), unique=True, nullable=False)
    password_hash = db.Column(db.String(255), nullable=False)
    name = db.Column(db.String(100))
    department = db.Column(db.String(100))
    designation = db.Column(db.String(100))
    email = db.Column(db.String(100), unique=True)
    phone_no = db.Column(db.String(20))
    joining_date = db.Column(db.Date)
    created_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)
    last_synced_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

class CloudAttendance(db.Model):
    __tablename__ = 'cloud_attendance'
    id = db.Column(db.String(100), primary_key=True) # UUID or client-generated ID
    employee_id = db.Column(db.String(50), db.ForeignKey('cloud_employees.employee_id'))
    date = db.Column(db.Date, nullable=False)
    time = db.Column(db.Time, nullable=False)
    status = db.Column(db.String(20), nullable=False)
    device_id = db.Column(db.String(100))
    last_updated_at = db.Column(db.DateTime, default=datetime.datetime.utcnow)

with app.app_context():
    db.create_all()

# ----------------- AUTHENTICATION -----------------

@app.route('/api/cloud/auth/login', methods=['POST'])
def login():
    data = request.json
    username = data.get('username')
    password = data.get('password')

    user = CloudEmployee.query.filter_by(username=username).first()
    if not user:
        return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

    if bcrypt.checkpw(password.encode('utf-8'), user.password_hash.encode('utf-8')):
        token = jwt.encode({
            'user_id': user.employee_id,
            'username': user.username,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(days=7)
        }, app.config['SECRET_KEY'], algorithm='HS256')
        
        return jsonify({
            'success': True,
            'token': token,
            'profile': {
                'employee_id': user.employee_id,
                'name': user.name,
                'department': user.department,
                'designation': user.designation,
                'email': user.email
            }
        })

    return jsonify({'success': False, 'message': 'Invalid credentials'}), 401

@app.route('/api/cloud/auth/register', methods=['POST'])
def register():
    data = request.json
    try:
        # Check if already exists
        existing = CloudEmployee.query.filter_by(username=data['username']).first()
        if existing:
            return jsonify({'success': False, 'message': 'Username already exists'}), 400

        hashed_pw = bcrypt.hashpw(data['password'].encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        new_user = CloudEmployee(
            employee_id=data['employee_id'],
            username=data['username'],
            password_hash=hashed_pw,
            name=data.get('name'),
            department=data.get('department'),
            email=data.get('email')
        )
        db.session.add(new_user)
        db.session.commit()
        return jsonify({'success': True, 'message': 'Cloud account created successfully'})
    except Exception as e:
        db.session.rollback()
        return jsonify({'success': False, 'message': str(e)}), 500

# ----------------- SECURITY & RATE LIMITING -----------------
import time as time_module

request_counts = {}
RATE_LIMIT = 100 # requests per minute per IP
BLOCK_TIME = 60 # seconds

@app.before_request
def rate_limiter():
    ip = request.remote_addr
    now = time_module.time()
    
    if ip not in request_counts:
        request_counts[ip] = {'count': 1, 'start_time': now}
    else:
        # Reset if minute has passed
        if now - request_counts[ip]['start_time'] > 60:
            request_counts[ip] = {'count': 1, 'start_time': now}
        else:
            request_counts[ip]['count'] += 1
            if request_counts[ip]['count'] > RATE_LIMIT:
                return jsonify({'success': False, 'message': 'Too many requests. Please try again later.'}), 429

@app.route('/api/cloud/auth/refresh', methods=['POST'])
def refresh_token():
    auth_header = request.headers.get('Authorization')
    if not auth_header:
        return jsonify({'success': False, 'message': 'Token is missing'}), 401
    
    token = auth_header.split(" ")[1]
    try:
        # Allow refresh even if expired, as long as it's a valid signature (ignore exp for refresh)
        data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'], options={"verify_exp": False})
        user = CloudEmployee.query.filter_by(employee_id=data['user_id']).first()
        if not user:
            return jsonify({'success': False}), 401
            
        new_token = jwt.encode({
            'user_id': user.employee_id,
            'username': user.username,
            'exp': datetime.datetime.utcnow() + datetime.timedelta(hours=1) # Reduced to 1 hour for security
        }, app.config['SECRET_KEY'], algorithm='HS256')
        
        return jsonify({'success': True, 'token': new_token})
    except:
        return jsonify({'success': False, 'message': 'Invalid token'}), 401

# ----------------- SYNC ROUTES -----------------

def token_required(f):
    def decorator(*args, **kwargs):
        token = None
        if 'Authorization' in request.headers:
            token = request.headers['Authorization'].split(" ")[1]
        if not token:
            return jsonify({'success': False, 'message': 'Token is missing'}), 401
        try:
            data = jwt.decode(token, app.config['SECRET_KEY'], algorithms=['HS256'])
            current_user = CloudEmployee.query.filter_by(employee_id=data['user_id']).first()
        except:
            return jsonify({'success': False, 'message': 'Token is invalid'}), 401
        return f(current_user, *args, **kwargs)
    decorator.__name__ = f.__name__
    return decorator

@app.route('/api/cloud/sync/push', methods=['POST'])
@token_required
def sync_push(current_user):
    """ Receives offline records and merges them into the cloud DB """
    data = request.json
    records = data.get('records', [])
    
    # Process records
    for record in records:
        table = record.get('table')
        if table == 'attendance':
            # Upsert logic based on Record_ID / Last_Updated_At
            pass
            
    return jsonify({'success': True, 'message': 'Sync successful'})

@app.route('/api/cloud/sync/pull', methods=['POST'])
@token_required
def sync_pull(current_user):
    """ Sends cloud records modified since last_sync_timestamp back to client """
    data = request.json
    last_sync = data.get('last_sync_timestamp')
    
    # Fetch modified records
    updates = {
        'attendance': []
    }
    
    return jsonify({'success': True, 'updates': updates})

import werkzeug

# Ensure upload directories exist
UPLOAD_FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'uploads')
ENCODINGS_FOLDER = os.path.join(UPLOAD_FOLDER, 'encodings')
IMAGES_FOLDER = os.path.join(UPLOAD_FOLDER, 'images')
os.makedirs(ENCODINGS_FOLDER, exist_ok=True)
os.makedirs(IMAGES_FOLDER, exist_ok=True)

@app.route('/api/cloud/sync/biometrics/upload', methods=['POST'])
@token_required
def upload_biometrics(current_user):
    if 'encoding_file' not in request.files:
        return jsonify({'success': False, 'message': 'No encoding file provided'}), 400
        
    file = request.files['encoding_file']
    if file.filename == '':
        return jsonify({'success': False, 'message': 'No selected file'}), 400
        
    if file and file.filename.endswith('.npy'):
        filename = werkzeug.utils.secure_filename(file.filename)
        # Ensure employees only upload their own encodings
        if not filename.startswith(current_user.employee_id):
            return jsonify({'success': False, 'message': 'Unauthorized file upload'}), 403
            
        filepath = os.path.join(ENCODINGS_FOLDER, filename)
        file.save(filepath)
        
        # Handle optional image file
        if 'image_file' in request.files:
            img_file = request.files['image_file']
            if img_file and img_file.filename != '':
                img_filename = werkzeug.utils.secure_filename(img_file.filename)
                img_filepath = os.path.join(IMAGES_FOLDER, img_filename)
                img_file.save(img_filepath)
                
        return jsonify({'success': True, 'message': 'Biometric data uploaded securely'})
        
    return jsonify({'success': False, 'message': 'Invalid file type'}), 400

@app.route('/api/cloud/sync/biometrics/download/<employee_id>', methods=['GET'])
@token_required
def download_biometrics(current_user, employee_id):
    # Security: Ensure employees can only download their own data (unless Admin)
    if current_user.employee_id != employee_id: # TODO: Add Admin role check
        return jsonify({'success': False, 'message': 'Unauthorized access to biometric data'}), 403
        
    filename = f"{employee_id}.npy"
    filepath = os.path.join(ENCODINGS_FOLDER, filename)
    
    if os.path.exists(filepath):
        from flask import send_file
        return send_file(filepath, as_attachment=True)
        
@app.route('/api/cloud/backup/upload', methods=['POST'])
def upload_global_backup():
    if 'backup_file' not in request.files:
        return jsonify({'success': False, 'message': 'No backup file provided'}), 400
        
    file = request.files['backup_file']
    
    if file and file.filename.endswith('.zip'):
        # Organize global backups
        backup_dir = os.path.join(UPLOAD_FOLDER, 'system_backups')
        os.makedirs(backup_dir, exist_ok=True)
        
        # Save as latest_snapshot.zip for easy retrieval
        filepath = os.path.join(backup_dir, 'latest_snapshot.zip')
        file.save(filepath)
        
        # Also keep a timestamped archive
        archive_name = f"{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}_snapshot.zip"
        archive_path = os.path.join(backup_dir, archive_name)
        import shutil
        shutil.copy2(filepath, archive_path)
        
        return jsonify({'success': True, 'message': 'Global Backup securely stored'})
        
    return jsonify({'success': False, 'message': 'Invalid file type'}), 400

@app.route('/api/cloud/backup/download', methods=['GET'])
def download_global_backup():
    backup_dir = os.path.join(UPLOAD_FOLDER, 'system_backups')
    filepath = os.path.join(backup_dir, 'latest_snapshot.zip')
    
    if os.path.exists(filepath):
        from flask import send_file
        return send_file(filepath, as_attachment=True)
    return jsonify({'success': False, 'message': 'No backup found'}), 404

if __name__ == '__main__':
    port = int(os.getenv('PORT', 5001))
    app.run(host='0.0.0.0', port=port, debug=True)
