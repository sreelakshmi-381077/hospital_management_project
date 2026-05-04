import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hospital_management.settings')
django.setup()

from django.contrib.auth.models import User

# Check if admin user already exists
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@hospital.com', 'admin@123')
    print("✓ Superuser 'admin' created successfully!")
    print("  Username: admin")
    print("  Password: admin@123")
else:
    print("✓ Superuser 'admin' already exists!")
    print("  Username: admin")
    print("  Password: admin@123")
