from flask import Flask, render_template, request, redirect, url_for, session, flash, jsonify
from datetime import datetime, timedelta
import csv
import os
import secrets
from functools import wraps

app = Flask(__name__)

# Make timedelta available in templates
@app.template_global()
def timedelta(**kwargs):
    from datetime import timedelta as td
    return td(**kwargs)

@app.template_filter('as_date')
def as_date_filter(s):
    if not s:
        return None
    try:
        return datetime.strptime(s, '%Y-%m-%d').date()
    except (ValueError, TypeError):
        return None

# Generate a secure random secret key for production use
app.secret_key = secrets.token_hex(32)

# Hardcoded privileged users
PRIVILEGED_USERS = {
    'risheekr': 'risheekr01010010',
    'vikasc': 'vikasc01010110'
}

# File paths for CSV data
USERS_FILE = 'data/users.csv'
TOPICS_FILE = 'data/topics.csv'
SCHEDULES_FILE = 'data/schedules.csv'
QUOTES_FILE = 'data/quotes.csv'

# Ensure data directory exists
os.makedirs('data', exist_ok=True)

def init_data_files():
    """Initialize CSV files if they don't exist"""
    if not os.path.exists(USERS_FILE):
        with open(USERS_FILE, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['username', 'password', 'name'])
    
    if not os.path.exists(TOPICS_FILE):
        with open(TOPICS_FILE, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['topic_id', 'topic_name'])
    
    if not os.path.exists(SCHEDULES_FILE):
        with open(SCHEDULES_FILE, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['schedule_id', 'topic_id', 'user_id', 'ps_link', 'date', 'completed'])
    
    if not os.path.exists(QUOTES_FILE):
        with open(QUOTES_FILE, 'w', newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(['quote_id', 'quote_text', 'author'])
            # Add some default quotes
            default_quotes = [
                ['1', 'The only way to do great work is to love what you do. If you haven\'t found it yet, keep looking. Don\'t settle.', 'Steve Jobs'],
                ['2', 'Success is not final, failure is not fatal: it is the courage to continue that counts.', 'Winston Churchill'],
                ['3', 'The future belongs to those who believe in the beauty of their dreams.', 'Eleanor Roosevelt'],
                ['4', 'Don\'t watch the clock; do what it does. Keep going.', 'Sam Levenson'],
                ['5', 'The only limit to our realization of tomorrow will be our doubts of today.', 'Franklin D. Roosevelt']
            ]
            for quote in default_quotes:
                writer.writerow(quote)

def login_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        return f(*args, **kwargs)
    return decorated_function

def admin_required(f):
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'user_id' not in session:
            return redirect(url_for('login'))
        if session['user_id'] not in PRIVILEGED_USERS:
            flash('Access denied. Admin privileges required.', 'error')
            return redirect(url_for('home'))
        return f(*args, **kwargs)
    return decorated_function

def get_users():
    """Get all users from CSV with error handling"""
    users = []
    if os.path.exists(USERS_FILE):
        try:
            with open(USERS_FILE, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                users = list(reader)
        except (csv.Error, UnicodeDecodeError, IOError) as e:
            print(f"Error reading users CSV: {e}")
            # Return empty list if file is corrupted
            users = []
    return users

def get_topics():
    """Get all topics from CSV with error handling"""
    topics = []
    if os.path.exists(TOPICS_FILE):
        try:
            with open(TOPICS_FILE, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                topics = list(reader)
        except (csv.Error, UnicodeDecodeError, IOError) as e:
            print(f"Error reading topics CSV: {e}")
            topics = []
    return topics

def get_schedules():
    """Get all schedules from CSV with error handling"""
    schedules = []
    if os.path.exists(SCHEDULES_FILE):
        try:
            with open(SCHEDULES_FILE, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                schedules = list(reader)
        except (csv.Error, UnicodeDecodeError, IOError) as e:
            print(f"Error reading schedules CSV: {e}")
            schedules = []
    return schedules

def get_quotes():
    """Get all quotes from CSV with error handling"""
    quotes = []
    if os.path.exists(QUOTES_FILE):
        try:
            with open(QUOTES_FILE, 'r', encoding='utf-8') as f:
                reader = csv.DictReader(f)
                quotes = list(reader)
        except (csv.Error, UnicodeDecodeError, IOError) as e:
            print(f"Error reading quotes CSV: {e}")
            quotes = []
    return quotes

def get_current_quote():
    """Get today's quote based on date"""
    quotes = get_quotes()
    if quotes:
        today = datetime.now().date()
        # Use a consistent base date for quote rotation (start of current year)
        base_date = datetime(today.year, 1, 1).date()
        quote_index = (today - base_date).days % len(quotes)
        return quotes[quote_index]
    return None

@app.route('/')
@login_required
def home():
    current_quote = get_current_quote()
    schedules = get_schedules()
    users = get_users()
    topics = get_topics()
    
    # Get the requested period from query parameters
    requested_period = request.args.get('period', 'current')
    target_date = request.args.get('date', None)
    
    # Get all unique schedule dates sorted
    all_schedule_dates = sorted(list(set([
        datetime.strptime(s['date'], '%Y-%m-%d').date() 
        for s in schedules
    ])))
    
    if not all_schedule_dates:
        # No schedules available
        today = datetime.now().date()  # Get system date even when no schedules
        return render_template('home.html', 
                             quote=current_quote,
                             target_schedules=[],
                             user_schedules=[],  # Empty user schedules when no schedules exist
                             target_period={'start': None, 'end': None},
                             nav_previous_date=None,
                             nav_next_date=None,
                             current_period_type=requested_period,
                             all_schedule_dates=[],
                             current_schedule_date=today,  # Use system date
                             users=users,
                             topics=topics,
                             current_user=session['user_id'],
                             period_dates=[])
    
    # Find the current period based on actual system date
    today = datetime.now().date()
    current_schedule_date = today  # Use system date as the current date
    
    # Find the closest schedule date to today (could be past, present, or future)
    closest_schedule_date = min(all_schedule_dates, key=lambda x: abs((x - today).days))
    
    # Create periods that ensure August 11 and August 12 come together
    # Special handling to make August 11 the start of a 2-day period
    target_date_aug11 = datetime(2025, 8, 11).date()
    
    first_schedule_date = all_schedule_dates[0]
    last_schedule_date = all_schedule_dates[-1]
    
    # Determine the start date for periods
    if target_date_aug11 in all_schedule_dates:
        # If August 11 is in the schedule, make it a period start
        # Calculate how many days before August 11 we need to go to align periods
        start_date = min(today - timedelta(days=1), first_schedule_date)
        
        # Adjust start_date so that August 11 falls on a period boundary
        days_to_aug11 = (target_date_aug11 - start_date).days
        adjustment = days_to_aug11 % 2
        if adjustment != 0:
            start_date = start_date - timedelta(days=adjustment)
    else:
        # If August 11 is not in schedule, use original logic
        start_date = min(today - timedelta(days=1), first_schedule_date)
    
    # End at the latest date between today and the last schedule date
    end_date = max(today, last_schedule_date)
    
    period_dates = []
    
    # Create 2-day periods starting from start_date
    current_period_start = start_date
    while current_period_start <= end_date:
        period_dates.append(current_period_start)
        current_period_start += timedelta(days=2)
    
    # Find which period contains today's date (system date)
    current_period_index = 0
    for i, period_start in enumerate(period_dates):
        period_end = period_start + timedelta(days=1)
        if today >= period_start and today <= period_end:
            current_period_index = i
            break
    # Note: Since we now create periods that include today, we should always find a match
    
    # Determine the target period
    if target_date:
        # If a specific date is requested, find which period it belongs to
        target_date_obj = datetime.strptime(target_date, '%Y-%m-%d').date()
        target_period_index = 0
        for i, period_start in enumerate(period_dates):
            period_end = period_start + timedelta(days=1)
            if target_date_obj >= period_start and target_date_obj <= period_end:
                target_period_index = i
                break
        target_start = period_dates[target_period_index]
    elif requested_period == 'previous':
        # Find the previous period
        target_period_index = max(0, current_period_index - 1)
        target_start = period_dates[target_period_index]
    elif requested_period == 'next':
        # Find the next period
        target_period_index = min(len(period_dates) - 1, current_period_index + 1)
        target_start = period_dates[target_period_index]
    else:  # current
        target_start = period_dates[current_period_index]
    
    target_end = target_start + timedelta(days=1)
    
    # Get schedules for the 2-day period (target_start and target_start + 1 day)
    target_schedules = []
    for s in schedules:
        schedule_date = datetime.strptime(s['date'], '%Y-%m-%d').date()
        if schedule_date >= target_start and schedule_date <= target_end:
            target_schedules.append(s)
    
    # Calculate navigation dates based on the target period
    target_period_index = period_dates.index(target_start) if target_start in period_dates else -1
    
    # Previous navigation date
    nav_previous_date = None
    if target_period_index > 0:
        nav_previous_date = period_dates[target_period_index - 1]
    
    # Next navigation date
    nav_next_date = None
    if target_period_index >= 0 and target_period_index < len(period_dates) - 1:
        nav_next_date = period_dates[target_period_index + 1]
    
    # Get all schedules for the current user (for responsibilities table)
    user_schedules = []
    for s in schedules:
        if s['user_id'] == session['user_id']:
            user_schedules.append(s)
    
    return render_template('home.html', 
                         quote=current_quote,
                         target_schedules=target_schedules,
                         user_schedules=user_schedules,  # All schedules for current user
                         target_period={'start': target_start, 'end': target_end},
                         nav_previous_date=nav_previous_date,
                         nav_next_date=nav_next_date,
                         current_period_type=requested_period,
                         all_schedule_dates=period_dates,
                         current_schedule_date=today,  # Use system date as current date
                         users=users,
                         topics=topics,
                         current_user=session['user_id'],
                         current_period_index=current_period_index,
                         period_dates=period_dates)

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        # INPUT VALIDATION - Fix for empty form submission crash
        username = request.form.get('username', '').strip()
        password = request.form.get('password', '').strip()
        
        # Validate required fields
        if not username or not password:
            flash('Username and password are required', 'error')
            return render_template('login.html')
        
        # Check privileged users first
        if username in PRIVILEGED_USERS and PRIVILEGED_USERS[username] == password:
            session['user_id'] = username
            session['is_admin'] = True
            flash('Welcome back, admin!', 'success')
            return redirect(url_for('home'))
        
        # Check normal users
        users = get_users()
        for user in users:
            if user['username'] == username and user['password'] == password:
                session['user_id'] = username
                session['is_admin'] = False
                flash('Welcome back!', 'success')
                return redirect(url_for('home'))
        
        flash('Invalid username or password', 'error')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.clear()
    flash('You have been logged out', 'info')
    return redirect(url_for('login'))

@app.route('/admin')
@admin_required
def admin():
    users = get_users()
    topics = get_topics()
    schedules = get_schedules()
    
    return render_template('admin.html', 
                         users=users, 
                         topics=topics, 
                         schedules=schedules)

@app.route('/admin/create_user', methods=['POST'])
@admin_required
def create_user():
    # INPUT VALIDATION - Fix for missing required fields crash
    username = request.form.get('username', '').strip()
    password = request.form.get('password', '').strip()
    name = request.form.get('name', '').strip()
    
    # Validate required fields
    if not username or not password or not name:
        flash('All fields (username, password, name) are required', 'error')
        return redirect(url_for('admin'))
    
    # Validate username format (no special characters that could cause issues)
    if len(username) < 3 or not username.replace('_', '').isalnum():
        flash('Username must be at least 3 characters and contain only letters, numbers, and underscores', 'error')
        return redirect(url_for('admin'))
    
    # Check if user already exists
    users = get_users()
    if any(user['username'] == username for user in users):
        flash('Username already exists', 'error')
        return redirect(url_for('admin'))
    
    # Add new user
    with open(USERS_FILE, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([username, password, name])
    
    flash('User created successfully', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/create_topic', methods=['POST'])
@admin_required
def create_topic():
    # INPUT VALIDATION - Fix for missing required fields crash
    topic_name = request.form.get('topic_name', '').strip()
    
    # Validate required fields
    if not topic_name:
        flash('Topic name is required', 'error')
        return redirect(url_for('admin'))
    
    # Validate topic name length
    if len(topic_name) < 2:
        flash('Topic name must be at least 2 characters long', 'error')
        return redirect(url_for('admin'))
    
    # Generate topic ID
    topics = get_topics()
    topic_id = str(len(topics) + 1)
    
    # Add new topic
    with open(TOPICS_FILE, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([topic_id, topic_name])
    
    flash('Topic created successfully', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/create_schedule', methods=['POST'])
@admin_required
def create_schedule():
    # INPUT VALIDATION - Fix for missing required fields crash
    topic_id = request.form.get('topic_id', '').strip()
    user_id = request.form.get('user_id', '').strip()
    ps_link = request.form.get('ps_link', '').strip()
    date = request.form.get('date', '').strip()
    
    # Validate required fields
    if not topic_id or not user_id or not ps_link or not date:
        flash('All fields (topic, user, link, date) are required', 'error')
        return redirect(url_for('admin'))
    
    # Validate date format
    try:
        datetime.strptime(date, '%Y-%m-%d')
    except ValueError:
        flash('Invalid date format. Please use YYYY-MM-DD format', 'error')
        return redirect(url_for('admin'))
    
    # Validate URL format (basic check)
    if not (ps_link.startswith('http://') or ps_link.startswith('https://')):
        flash('Link must be a valid URL starting with http:// or https://', 'error')
        return redirect(url_for('admin'))
    
    # Check for duplicate schedule (same topic, user, date)
    schedules = get_schedules()
    for schedule in schedules:
        if (schedule['topic_id'] == topic_id and 
            schedule['user_id'] == user_id and 
            schedule['date'] == date):
            flash('A schedule already exists for this topic, user, and date', 'error')
            return redirect(url_for('admin'))
    
    # Generate schedule ID
    schedules = get_schedules()
    schedule_id = str(len(schedules) + 1)
    
    # Add new schedule
    with open(SCHEDULES_FILE, 'a', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([schedule_id, topic_id, user_id, ps_link, date, 'false'])
    
    flash('Schedule created successfully', 'success')
    return redirect(url_for('admin'))

@app.route('/admin/toggle_completion', methods=['POST'])
@admin_required
def toggle_completion():
    schedule_id = request.form['schedule_id']
    completed = request.form['completed']
    
    # Update schedule completion status
    schedules = get_schedules()
    updated_schedules = []
    
    for schedule in schedules:
        if schedule['schedule_id'] == schedule_id:
            schedule['completed'] = completed
        updated_schedules.append(schedule)
    
    # Write back to file
    with open(SCHEDULES_FILE, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['schedule_id', 'topic_id', 'user_id', 'ps_link', 'date', 'completed'])
        for schedule in updated_schedules:
            writer.writerow([schedule['schedule_id'], schedule['topic_id'], schedule['user_id'], 
                           schedule['ps_link'], schedule['date'], schedule['completed']])
    
    return jsonify({'success': True})

@app.route('/change_password', methods=['GET', 'POST'])
@login_required
def change_password():
    if request.method == 'POST':
        # INPUT VALIDATION - Fix for missing required fields crash
        current_password = request.form.get('current_password', '').strip()
        new_password = request.form.get('new_password', '').strip()
        confirm_password = request.form.get('confirm_password', '').strip()
        
        # Validate required fields
        if not current_password or not new_password or not confirm_password:
            flash('All password fields are required', 'error')
            return render_template('change_password.html')
        
        # Validate password length
        if len(new_password) < 6:
            flash('New password must be at least 6 characters long', 'error')
            return render_template('change_password.html')
        
        if new_password != confirm_password:
            flash('New passwords do not match', 'error')
            return render_template('change_password.html')
        
        # Check current password
        if session['user_id'] in PRIVILEGED_USERS:
            if PRIVILEGED_USERS[session['user_id']] != current_password:
                flash('Current password is incorrect', 'error')
                return render_template('change_password.html')
            
            # Update privileged user password in memory (Note: This won't persist after restart)
            PRIVILEGED_USERS[session['user_id']] = new_password
            flash('Password changed successfully! (Note: Admin password will reset on app restart)', 'warning')
            return redirect(url_for('home'))
        else:
            users = get_users()
            for user in users:
                if user['username'] == session['user_id']:
                    if user['password'] != current_password:
                        flash('Current password is incorrect', 'error')
                        return render_template('change_password.html')
                    
                    # Update password
                    updated_users = []
                    for u in users:
                        if u['username'] == session['user_id']:
                            u['password'] = new_password
                        updated_users.append(u)
                    
                    with open(USERS_FILE, 'w', newline='', encoding='utf-8') as f:
                        writer = csv.writer(f)
                        writer.writerow(['username', 'password', 'name'])
                        for user in updated_users:
                            writer.writerow([user['username'], user['password'], user['name']])
                    
                    flash('Password changed successfully', 'success')
                    return redirect(url_for('home'))
            
            flash('User not found', 'error')
    
    return render_template('change_password.html')

@app.route('/admin/delete_user/<username>')
@admin_required
def delete_user(username):
    if username in PRIVILEGED_USERS:
        flash('Cannot delete privileged users', 'error')
        return redirect(url_for('admin'))
    
    # Remove user from CSV
    users = get_users()
    updated_users = [user for user in users if user['username'] != username]
    
    with open(USERS_FILE, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['username', 'password', 'name'])
        for user in updated_users:
            writer.writerow([user['username'], user['password'], user['name']])
    
    flash(f'User {username} deleted successfully', 'success')
    return redirect(url_for('admin'))

if __name__ == '__main__':
    init_data_files()
    app.run(debug=True)
