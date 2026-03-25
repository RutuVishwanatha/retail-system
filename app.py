import os
from flask import Flask, render_template, redirect, url_for, session, g
from flask_wtf.csrf import CSRFProtect
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from dotenv import load_dotenv

load_dotenv(override=True)

# Initialize App
app = Flask(__name__)
app.config['SECRET_KEY'] = os.environ.get('FLASK_SECRET_KEY', 'default-dev-key')
app.config['SESSION_COOKIE_HTTPONLY'] = True
app.config['SESSION_COOKIE_SECURE'] = False # Set to False for local HTTP development!
app.config['WTF_CSRF_ENABLED'] = False # Force disable CSRF for local testing to stop token drop errors!
app.config['PERMANENT_SESSION_LIFETIME'] = 1800 # 30 minutes

# CSRF Protection
csrf = CSRFProtect(app)

# Brute Force Protection (Rate Limiting)
limiter = Limiter(
    get_remote_address,
    app=app,
    default_limits=["200 per day", "50 per hour"],
    storage_uri="memory://"
)

# Load context data for templates
@app.before_request
def load_logged_in_user():
    user_id = session.get('user_id')
    role_id = session.get('role_id')
    username = session.get('username')
    
    if user_id is None:
        g.user = None
    else:
        g.user = {
            'id': user_id,
            'role_id': role_id,
            'username': username
        }

# Import Blueprints
from routes.auth import auth_bp
from routes.inventory import inventory_bp
from routes.sales import sales_bp
from routes.procurement import procurement_bp
from routes.chatbot import chatbot_bp

# Register Blueprints
app.register_blueprint(auth_bp)
app.register_blueprint(inventory_bp)
app.register_blueprint(sales_bp)
app.register_blueprint(procurement_bp)
app.register_blueprint(chatbot_bp)

# Error handlers
app.register_error_handler(404, lambda e: (render_template('404.html'), 404))
app.register_error_handler(500, lambda e: (render_template('500.html'), 500))


@app.route('/')
def index():
    if g.user:
        return redirect(url_for('inventory.dashboard'))
    return redirect(url_for('auth.login'))

if __name__ == '__main__':
    app.run(debug=True, port=5000)
