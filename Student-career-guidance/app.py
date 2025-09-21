# ==============================================================================
# IMPORTS AND INITIAL SETUP
# ==============================================================================
import os
import pickle
import json
import pandas as pd
from datetime import datetime
from functools import wraps
from flask import Flask, render_template, request, flash, redirect, url_for, abort
from flask_sqlalchemy import SQLAlchemy
from flask_bcrypt import Bcrypt
from flask_login import (
    LoginManager, login_user, logout_user, login_required,
    current_user, UserMixin
)

# Local imports
from models import db, User, GuidanceResult, Goal
from career_data import get_career_details

import os

# ======================================================================
# FLASK APPLICATION CONFIGURATION
# ======================================================================
app = Flask(__name__)
app.config['SECRET_KEY'] = 'this_is_a_very_long_and_secure_secret_key_for_the_mega_app'

# Detect base directory properly (works in notebook too)
try:
    basedir = os.path.abspath(os.path.dirname(__file__))
except NameError:
    basedir = os.getcwd()  # fallback for Jupyter/IPython

# Ensure instance folder exists
instance_dir = os.path.join(basedir, "instance")
os.makedirs(instance_dir, exist_ok=True)

# Database path inside instance/
db_path = os.path.join(instance_dir, "compass.db")
app.config['SQLALCHEMY_DATABASE_URI'] = f"sqlite:///{db_path}"
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

# ==============================================================================
# EXTENSIONS INITIALIZATION
# ==============================================================================
db.init_app(app)
bcrypt = Bcrypt(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'
login_manager.login_message = 'You must be logged in to access this page.'
login_manager.login_message_category = 'info'

# ==============================================================================
# LOAD MACHINE LEARNING MODEL AND ENCODER
# ==============================================================================
model = None
label_encoder = None

try:
    model = pickle.load(open('model/model.pkl', 'rb'))
    label_encoder = pickle.load(open('model/label_encoder.pkl', 'rb'))
    print("✅ Machine Learning model and encoder loaded successfully.")
except Exception as e:
    print(f"⚠️ WARNING: Could not load ML model. Run train.py first. Error: {e}")

# ==============================================================================
# USER LOADER AND CUSTOM DECORATORS
# ==============================================================================
@login_manager.user_loader
def load_user(user_id):
    """Flask-Login function to retrieve a user from the database."""
    return User.query.get(int(user_id))

def admin_required(f):
    """Custom decorator to restrict access to admin-only pages."""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash("You do not have permission to access this page.", "danger")
            return redirect(url_for('dashboard'))
        return f(*args, **kwargs)
    return decorated_function

# ==============================================================================
# AUTHENTICATION ROUTES (Login, Signup, Logout)
# ==============================================================================
@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        user = User.query.filter_by(username=username).first()
        if user and bcrypt.check_password_hash(user.password, password):
            login_user(user, remember=True)
            flash(f"Welcome back, {user.username}!", "success")
            return redirect(url_for('dashboard'))
        else:
            flash('Login failed. Please check your credentials.', 'danger')
    return render_template('auth/login.html')

@app.route('/signup', methods=['POST'])
def signup():
    if current_user.is_authenticated:
        return redirect(url_for('dashboard'))
    username = request.form.get('username')
    password = request.form.get('password')

    # Basic password strength check
    if len(password) < 8:
        flash('Password must be at least 8 characters long.', 'warning')
        return redirect(url_for('login'))

    user_exists = User.query.filter_by(username=username).first()
    if user_exists:
        flash('Username already exists. Please choose a different one.', 'warning')
        return redirect(url_for('login'))
    
    hashed_password = bcrypt.generate_password_hash(password).decode('utf-8')
    
    # The first user to register becomes the admin
    role = 'admin' if User.query.count() == 0 else 'user'
    
    new_user = User(username=username, password=hashed_password, role=role)
    db.session.add(new_user)
    db.session.commit()
    
    flash(f'Account created for {username}! You can now log in.', 'success')
    if role == 'admin':
        flash('Congratulations! You are the first user and assigned as admin.', 'info')
    return redirect(url_for('login'))

@app.route('/logout')
@login_required
def logout():
    logout_user()
    flash("You have been successfully logged out.", "info")
    return redirect(url_for('landing'))

# ==============================================================================
# MAIN APPLICATION ROUTES
# ==============================================================================
@app.route('/')
def landing():
    return render_template('landing.html')

@app.route('/dashboard')
@login_required
def dashboard():
    last_result = GuidanceResult.query.filter_by(user_id=current_user.id).order_by(GuidanceResult.timestamp.desc()).first()
    active_goals_count = Goal.query.filter_by(user_id=current_user.id, is_completed=False).count()
    completed_goals_count = Goal.query.filter_by(user_id=current_user.id, is_completed=True).count()
    total_assessments = GuidanceResult.query.filter_by(user_id=current_user.id).count()
    
    stats = {
        'active_goals': active_goals_count,
        'completed_goals': completed_goals_count,
        'total_assessments': total_assessments
    }
    return render_template('main/dashboard.html', name=current_user.username, last_result=last_result, stats=stats)

@app.route('/profile')
@login_required
def profile():
    return render_template('main/profile.html', user=current_user)

@app.route('/assessment')
@login_required
def assessment():
    if model is None:
        flash("The prediction model is not available. Please contact the site administrator.", "danger")
        return redirect(url_for('dashboard'))
    form_fields = getattr(model, "feature_names_in_", [])
    return render_template('main/assessment.html', fields=form_fields)

@app.route('/process_assessment', methods=['POST'])
@login_required
def process_assessment():
    if model is None or label_encoder is None:
        flash("Model is not available for prediction.", "danger")
        return redirect(url_for('dashboard'))
    
    form_data = request.form.to_dict()
    try:
        input_data = [int(value) for value in form_data.values()]
    except ValueError:
        flash("Invalid input data. Please enter valid numbers.", "danger")
        return redirect(url_for('assessment'))

    input_df = pd.DataFrame([input_data], columns=form_data.keys())
    prediction_encoded = model.predict(input_df)[0]
    career_prediction = label_encoder.inverse_transform([prediction_encoded])[0]

    new_result = GuidanceResult(
        user_id=current_user.id,
        inputs_json=json.dumps(form_data),
        recommended_career=career_prediction
    )
    db.session.add(new_result)
    db.session.commit()
    flash('Your AI-powered career recommendation is ready!', 'success')
    return render_template('main/results.html', career=career_prediction)

@app.route('/history')
@login_required
def history():
    page = request.args.get('page', 1, type=int)
    per_page = 5
    user_history = GuidanceResult.query.filter_by(user_id=current_user.id).order_by(GuidanceResult.timestamp.desc()).paginate(page=page, per_page=per_page)
    return render_template('main/history.html', history_pages=user_history)

@app.route('/career/<path:career_name>')
@login_required
def career_detail(career_name):
    details = get_career_details(career_name)
    return render_template('main/career_detail.html', title=career_name, details=details)

@app.route('/search')
@login_required
def search():
    query = request.args.get('query', '').strip()
    if not query:
        return redirect(url_for('dashboard'))
    from career_data import CAREER_DETAILS
    results = {name: data for name, data in CAREER_DETAILS.items() if query.lower() in name.lower()}
    return render_template('main/search_results.html', query=query, results=results)

# ==============================================================================
# GOAL MANAGEMENT ROUTES
# ==============================================================================
@app.route('/goals', methods=['GET', 'POST'])
@login_required
def goals():
    if request.method == 'POST':
        goal_content = request.form.get('content')
        if goal_content and len(goal_content) > 3:
            new_goal = Goal(content=goal_content, user_id=current_user.id)
            db.session.add(new_goal)
            db.session.commit()
            flash('New goal has been added!', 'success')
        else:
            flash('Goal content must be longer than 3 characters.', 'warning')
        return redirect(url_for('goals'))
    
    user_goals = Goal.query.filter_by(user_id=current_user.id).order_by(Goal.is_completed, Goal.date_created.desc()).all()
    return render_template('main/goals.html', goals=user_goals)

@app.route('/goals/toggle/<int:goal_id>')
@login_required
def toggle_goal(goal_id):
    goal = Goal.query.get_or_404(goal_id)
    if goal.user_id != current_user.id:
        abort(403)
    goal.is_completed = not goal.is_completed
    db.session.commit()
    status = "complete" if goal.is_completed else "active"
    flash(f'Goal marked as {status}!', 'info')
    return redirect(url_for('goals'))

@app.route('/goals/delete/<int:goal_id>')
@login_required
def delete_goal(goal_id):
    goal = Goal.query.get_or_404(goal_id)
    if goal.user_id != current_user.id:
        abort(403)
    db.session.delete(goal)
    db.session.commit()
    flash('Goal has been removed.', 'info')
    return redirect(url_for('goals'))

# ==============================================================================
# ADMIN PANEL ROUTES
# ==============================================================================
@app.route('/admin')
@login_required
@admin_required
def admin_dashboard():
    all_users = User.query.order_by(User.join_date.desc()).all()
    return render_template('admin/dashboard.html', users=all_users)

@app.route('/admin/user/<int:user_id>')
@login_required
@admin_required
def admin_user_detail(user_id):
    user = User.query.get_or_404(user_id)
    page = request.args.get('page', 1, type=int)
    per_page = 5
    user_history = GuidanceResult.query.filter_by(user_id=user.id).order_by(GuidanceResult.timestamp.desc()).paginate(page=page, per_page=per_page)
    return render_template('admin/user_detail.html', user=user, history_pages=user_history)

# ==============================================================================
# MAIN EXECUTION POINT
# ==============================================================================
if __name__ == '__main__':
    with app.app_context():
        db.create_all()
        print(f"✅ Database ready at: {db_path}")
    app.run(debug=True)
