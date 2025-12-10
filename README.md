# Touri.pk - Tourist Destination Guide

A minimal prototype of the Touri.pk web application for exploring Northern Pakistan's destinations and local products.

## Prerequisites

- Python 3.x
- pip (Python package manager)

## Installation Steps

1. Clone or download this repository
2. Navigate to the project directory
3. Install required packages:
```bash
pip install django --break-system-packages
```

4. Initialize the database:
```bash
python3 manage.py makemigrations
python3 manage.py migrate
```

5. Load sample data:
```bash
python3 manage.py loaddata content/fixtures/initial_data.json
```

6. Create a superuser (admin account):
```bash
python3 manage.py createsuperuser
```

7. **Configure AI Chatbot** (Optional):
   - Get a DeepSeek API key from https://platform.deepseek.com/
   - Edit `chatbot/config.py` and add your API key
   - See `CHATBOT_SETUP.md` for detailed instructions

## Running the Application

1. Start the development server:
```bash
python3 manage.py runserver
```

2. Access the application:
   - Main website: http://127.0.0.1:8000/
   - Admin interface: http://127.0.0.1:8000/admin/

## Features

- User Authentication (Register/Login)
- Tourist Destination Guide
- Local Products Marketplace
- **AI Travel Assistant Chatbot** (New!)
- Cost Calculator for Trip Planning
- Weather Information
- Admin Interface for Content Management
- Enhanced Modern UI with Animations

## Default Sample Data

The application comes with sample data including:
- 3 tourist destinations (Hunza Valley, Skardu, Swat Valley)
- 3 local products (Dried Apricots, Traditional Shawl, Handicraft Box)

## Notes

- This is a prototype version for demonstration purposes
- Uses placeholder images for destinations and products
- All passwords are handled securely with Django's authentication system