import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hospital_management.settings')
django.setup()

from django.contrib.auth.models import User
from users.models import UserProfile

# Fix admin user - ensure it has a profile
admin_user = User.objects.get(username='admin')
print(f"Found admin user: {admin_user.username}")

# Check if profile exists
if not UserProfile.objects.filter(user=admin_user).exists():
    profile = UserProfile.objects.create(user=admin_user, role='admin', phone='0000000000')
    print(f"✓ Created profile for admin user with role: {profile.role}")
else:
    profile = admin_user.profile
    print(f"✓ Admin user already has profile with role: {profile.role}")

# Fix any other users without profiles
all_users = User.objects.all()
for user in all_users:
    if not UserProfile.objects.filter(user=user).exists():
        if user.is_superuser:
            UserProfile.objects.create(user=user, role='admin')
            print(f"✓ Created admin profile for {user.username}")
        else:
            # Default to patient if no role specified
            UserProfile.objects.create(user=user, role='patient')
            print(f"✓ Created patient profile for {user.username}")

print("\n✓ All user profiles fixed!")
