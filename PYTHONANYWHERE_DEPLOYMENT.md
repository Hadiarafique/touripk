# PythonAnywhere Deployment Guide for TouriPK

## Step 1: Sign Up
1. Go to https://www.pythonanywhere.com
2. Create a **free Beginner account**
3. Note your username (you'll need it)

## Step 2: Upload Your Project

### Option A: Using Git (Recommended)
```bash
# In PythonAnywhere Bash console:
cd ~
git clone <your-repository-url> touripk
cd touripk
```

### Option B: Upload Files
1. Go to **Files** tab
2. Upload your project as ZIP
3. Extract it in your home directory

## Step 3: Create Virtual Environment
```bash
# In Bash console:
mkvirtualenv --python=/usr/bin/python3.10 touripk
cd ~/touripk  # or your project folder name
pip install -r requirements.txt
```

## Step 4: Database Setup
```bash
python manage.py migrate
python manage.py collectstatic --noinput
```

## Step 5: Create Superuser
```bash
python manage.py createsuperuser
```

## Step 6: Configure Web App
1. Go to **Web** tab
2. Click "Add a new web app"
3. Choose "Manual configuration"
4. Select **Python 3.10**
5. Click through to create

## Step 7: Configure Paths
In the Web tab:
- **Source code**: `/home/YOUR_USERNAME/touripk`
- **Working directory**: `/home/YOUR_USERNAME/touripk`
- **Virtualenv**: `/home/YOUR_USERNAME/.virtualenvs/touripk`

## Step 8: Edit WSGI File
Click on the WSGI configuration file link and replace ALL content with:

```python
import os
import sys

# Add your project directory to the sys.path
path = '/home/YOUR_USERNAME/touripk'  # CHANGE YOUR_USERNAME
if path not in sys.path:
    sys.path.insert(0, path)

# Set environment variable for Django settings
os.environ['DJANGO_SETTINGS_MODULE'] = 'touripk.settings'

# Import Django WSGI application
from django.core.wsgi import get_wsgi_application
application = get_wsgi_application()
```

**Remember to replace `YOUR_USERNAME` with your actual PythonAnywhere username!**

## Step 9: Configure Static Files
In the Web tab, under **Static files** section, add:
- URL: `/static/`
- Directory: `/home/YOUR_USERNAME/touripk/static/`

Add another:
- URL: `/media/`
- Directory: `/home/YOUR_USERNAME/touripk/media/`

## Step 10: Set Environment Variables
Create `.env` file in your project directory:

```bash
cd ~/touripk
nano .env
```

Add these lines (update YOUR_USERNAME):
```
SECRET_KEY=your-secret-key-here
DEBUG=False
ALLOWED_HOSTS=YOUR_USERNAME.pythonanywhere.com,localhost,127.0.0.1
WEATHERAPI_KEY=51669905e0fc4974b5b131221251012
```

Save (Ctrl+O, Enter, Ctrl+X)

## Step 11: Reload Web App
1. Go back to **Web** tab
2. Click the green **"Reload YOUR_USERNAME.pythonanywhere.com"** button
3. Wait for reload to complete

## Step 12: Test Your Site
Visit: `https://YOUR_USERNAME.pythonanywhere.com`

## Troubleshooting

### Check Error Logs
Go to Web tab → Click on error log link

### Common Issues:

**1. ImportError / Module not found**
```bash
workon touripk
pip install -r requirements.txt
```

**2. Static files not loading**
```bash
python manage.py collectstatic --noinput
```
Then add static files mapping in Web tab.

**3. Database errors**
```bash
python manage.py migrate
```

**4. Permission errors**
```bash
chmod -R 755 ~/touripk
```

### Test in Console
```bash
workon touripk
cd ~/touripk
python manage.py check
```

## Important Notes

**Free Account Limitations:**
- 1 web app only
- 512MB disk space
- Your app sleeps after 3 months of inactivity
- Limited daily CPU usage
- No WebSocket support (chatbot real-time features won't work)

**For Production:**
- Consider upgrading to paid plan ($5/month) for better performance
- Use proper SECRET_KEY (generate new one)
- Set DEBUG=False
- Configure email backend for password reset
- Set up daily backups

**Update Your App:**
```bash
cd ~/touripk
git pull  # if using git
python manage.py migrate
python manage.py collectstatic --noinput
# Then reload from Web tab
```

## Your App URLs
- **Main site**: https://YOUR_USERNAME.pythonanywhere.com
- **Admin panel**: https://YOUR_USERNAME.pythonanywhere.com/admin
- **Login**: https://YOUR_USERNAME.pythonanywhere.com/users/login

---

**Need Help?**
- PythonAnywhere Forums: https://www.pythonanywhere.com/forums/
- PythonAnywhere Help: https://help.pythonanywhere.com/

**Ready to deploy!** 🚀
