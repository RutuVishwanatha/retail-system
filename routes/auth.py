from flask import Blueprint, render_template, request, redirect, url_for, flash, session, g
from markupsafe import escape
from services.supabase_client import supabase
import bcrypt
import re

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

def validate_password(password):
    return len(password) >= 8 and re.search(r"[a-zA-Z]", password) and re.search(r"[0-9]", password)

@auth_bp.route('/login', methods=['GET', 'POST'])
def login():
    if g.user:
        return redirect(url_for('inventory.dashboard'))
        
    if request.method == 'POST':
        email = escape(request.form.get('email', '')).strip()
        password = request.form.get('password', '')
        
        user_response = supabase.table('users').select('*').eq('email', email).limit(1).execute()
        
        if user_response.data and len(user_response.data) > 0:
            user = user_response.data[0]
            if bcrypt.checkpw(password.encode('utf-8'), user['password_hash'].encode('utf-8')):
                session.clear() # Prevent session fixation
                session.permanent = True
                session['user_id'] = user['id']
                session['role_id'] = user['role_id']
                session['username'] = user['username']
                
                flash("Login successful!", "success")
                return redirect(url_for('inventory.dashboard'))
            else:
                flash("Invalid email or password.", "danger")
        else:
            flash("Invalid email or password.", "danger")

    return render_template('auth/login.html')

@auth_bp.route('/register', methods=['GET', 'POST'])
def register():
    if g.user:
        return redirect(url_for('inventory.dashboard'))
        
    if request.method == 'POST':
        username = escape(request.form.get('username', '')).strip()
        email = escape(request.form.get('email', '')).strip()
        password = request.form.get('password', '')
        
        # Validation
        if not username or not email or not password:
            flash("All fields are required.", "danger")
            return redirect(url_for('auth.register'))
            
        if not validate_password(password):
            flash("Password must be at least 8 characters long, containing letters and numbers.", "danger")
            return redirect(url_for('auth.register'))

        # Check existing user
        existing = supabase.table('users').select('id').eq('email', email).execute()
        if existing.data and len(existing.data) > 0:
            flash("Email is already registered.", "danger")
            return redirect(url_for('auth.register'))
            
        hashed_pw = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')
        
        # Insert user (default role 2: Staff)
        # Note: Role ID might need to be created if not exists, Assuming 2=Staff
        supabase.table('users').insert({
            'username': username,
            'email': email,
            'password_hash': hashed_pw,
            'role_id': 2 
        }).execute()
        
        flash("Registration successful. Please log in.", "success")
        return redirect(url_for('auth.login'))

    return render_template('auth/register.html')

@auth_bp.route('/logout')
def logout():
    session.clear()
    flash("You have been logged out.", "info")
    return redirect(url_for('auth.login'))
