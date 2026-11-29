
import os
import sys

# Add the backend root directory to Python's path
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, BASE_DIR)

# Tell Django which settings file to use
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings")

# Load Django application
from django.core.wsgi import get_wsgi_application

app = get_wsgi_application()
