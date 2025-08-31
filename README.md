# DSA Web Application

A comprehensive web application for managing Data Structures and Algorithms (DSA) problem-solving schedules with user management, schedule tracking, and administrative controls.

## Features

### User Management
- **Privileged Users (Hardcoded)**: 
  - Username: `risheekr`, Password: `risheekr01010010`
  - Username: `supritu`, Password: `supritu01010011`
- **Normal Users**: Created by privileged users, can change their own passwords
- **User Deletion**: Privileged users can delete normal users

### Daily Quote System
- Displays motivational quotes at the top of the homepage
- Quotes change daily at 12:00 AM
- Stored in CSV format for easy management

### Schedule Management
- **2-Day Schedule Blocks**: Schedules are organized in 2-day periods
- **Color-Coded Status**:
  - 🔴 Red: Task not completed
  - 🟢 Green: Task completed
- **Access Control**:
  - Current Schedule: Only assigned users can access their PS
  - Previous Schedule: All PS boxes are accessible to everyone
  - Next Schedule: All boxes are greyed out and inaccessible

### Schedule Table Features
- **Interactive Boxes**: Click to access Google Doc links
- **Admin Controls**: Privileged users can toggle completion status
- **Navigation**: Previous/Next buttons to navigate between schedules
- **User Information**: Displays Name and PS ID for each user

### My Responsibilities Section
- 2-column table showing Topic Name and PS links
- Accessible links for:
  - User's own PS in current schedule
  - Any PS in previous schedule

### Admin Panel Capabilities
- **User Management**: Create and delete users
- **Topic Management**: Create new topics
- **Schedule Management**: Create schedules with Google Doc links
- **Completion Tracking**: Toggle PS completion status
- **System Settings**: Set initial start date for scheduling system

## Technical Stack

- **Backend**: Flask (Python)
- **Frontend**: Bootstrap 5, Font Awesome
- **Data Storage**: CSV files (no database required)
- **Styling**: Modern gradient design with glassmorphism effects

## Installation & Setup

### Prerequisites
- Python 3.7 or higher
- pip (Python package installer)

### Installation Steps

1. **Clone or download the project files**

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run the application**:
   ```bash
   python app.py
   ```

4. **Access the application**:
   - Open your web browser
   - Navigate to `http://localhost:5000`
   - Login with admin credentials:
     - Username: `risheekr`, Password: `risheekr01010010`
     - Or Username: `supritu`, Password: `supritu01010011`

## File Structure

```
DSA_WEB_APP/
├── app.py                 # Main Flask application
├── requirements.txt       # Python dependencies
├── README.md             # This file
├── templates/            # HTML templates
│   ├── base.html         # Base template with styling
│   ├── login.html        # Login page
│   ├── home.html         # Main homepage
│   ├── admin.html        # Admin panel
│   └── change_password.html # Password change page
└── data/                 # CSV data files (created automatically)
    ├── users.csv         # User data
    ├── topics.csv        # Topic data
    ├── schedules.csv     # Schedule data
    ├── quotes.csv        # Daily quotes
    └── settings.json     # Application settings
```

## Usage Guide

### For Admin Users

1. **Login** with admin credentials
2. **Access Admin Panel** from the navigation menu
3. **Create Users**:
   - Fill in username, password, full name, and PS ID
   - Click "Create User"
4. **Create Topics**:
   - Enter topic name
   - Click "Create Topic"
5. **Create Schedules**:
   - Select topic and user
   - Enter Google Doc PS link
   - Set start and end dates
   - Click "Create Schedule"
6. **Manage Completion Status**:
   - Click on schedule boxes to toggle completion
   - Green = completed, Red = incomplete

### For Normal Users

1. **Login** with credentials provided by admin
2. **View Schedule**: See current, previous, and next schedules
3. **Access PS**: Click on your assigned boxes to open Google Docs
4. **Change Password**: Use the "Change Password" option in navigation
5. **View Responsibilities**: Check "My Responsibilities" section

## Data Management

### CSV Files
- **users.csv**: Stores normal user accounts
- **topics.csv**: Stores DSA topics
- **schedules.csv**: Stores schedule assignments and completion status
- **quotes.csv**: Stores daily motivational quotes
- **settings.json**: Stores application settings (start date)

### Adding Quotes
Edit `data/quotes.csv` to add more daily quotes:
```csv
quote_id,quote_text,author
6,"Your new quote here","Author Name"
```

## Security Features

- **Session Management**: Secure user sessions
- **Access Control**: Role-based permissions
- **Input Validation**: Form validation and sanitization
- **CSRF Protection**: Built-in Flask security features

## Customization

### Changing Admin Credentials
Edit the `PRIVILEGED_USERS` dictionary in `app.py`:
```python
PRIVILEGED_USERS = {
    'newadmin': 'newpassword',
    'anotheradmin': 'anotherpassword'
}
```

### Modifying Styling
Edit the CSS in `templates/base.html` to customize the appearance.

### Adding Features
The modular structure makes it easy to add new features:
- Add new routes in `app.py`
- Create new templates in `templates/`
- Extend CSV files for additional data

## Troubleshooting

### Common Issues

1. **Port already in use**:
   - Change the port in `app.py`: `app.run(debug=True, port=5001)`

2. **CSV files not found**:
   - The application creates them automatically on first run

3. **Login issues**:
   - Ensure you're using the correct admin credentials
   - Check that normal users exist in the system

### Support
For issues or questions, check the application logs or contact the development team.

## License

This project is developed for educational and organizational use. 