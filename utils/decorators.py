from functools import wraps
from flask import g, redirect, url_for, flash, request

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not g.user:
            flash("Please log in to access this page.", "warning")
            return redirect(url_for('auth.login', next=request.url))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not g.user or g.user.get('role_id') != 1:  # Assuming 1 is Admin
            flash("Administrator access required for this action.", "danger")
            return redirect(url_for('inventory.dashboard'))
        return f(*args, **kwargs)
    return decorated_function
