import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'luxury_core.settings')

print("1. Importing django...")
import django
print("2. Setting up django...")
django.setup()
print("3. Getting WSGI application...")
from django.core.wsgi import get_wsgi_application
app = get_wsgi_application()
print("4. Done! App is:", app)
