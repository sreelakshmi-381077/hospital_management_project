import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hospital_management.settings')
django.setup()

from django.contrib.auth.models import User
from users.models import UserProfile, DoctorProfile, PatientProfile
from datetime import date

# Create test admin user
if not User.objects.filter(username='admin').exists():
    admin = User.objects.create_superuser('admin', 'admin@hospital.com', 'admin@123')
    admin.first_name = 'Admin'
    admin.last_name = 'User'
    admin.save()
    UserProfile.objects.create(user=admin, role='admin', phone='1234567890')
    print("✓ Admin user created: admin / admin@123")
else:
    print("✓ Admin user already exists")

# Create test doctor users
doctor_data = [
    {
        'username': 'dr_smith',
        'email': 'smith@hospital.com',
        'password': 'doctor@123',
        'first_name': 'John',
        'last_name': 'Smith',
        'specialty': 'Cardiology',
        'license_number': 'LIC001',
        'experience_years': 10,
    },
    {
        'username': 'dr_jones',
        'email': 'jones@hospital.com',
        'password': 'doctor@123',
        'first_name': 'Sarah',
        'last_name': 'Jones',
        'specialty': 'Neurology',
        'license_number': 'LIC002',
        'experience_years': 8,
    },
]

for doc in doctor_data:
    if not User.objects.filter(username=doc['username']).exists():
        user = User.objects.create_user(
            username=doc['username'],
            email=doc['email'],
            password=doc['password'],
            first_name=doc['first_name'],
            last_name=doc['last_name'],
        )
        UserProfile.objects.create(user=user, role='doctor', phone='0987654321')
        DoctorProfile.objects.create(
            user=user,
            specialty=doc['specialty'],
            license_number=doc['license_number'],
            experience_years=doc['experience_years'],
        )
        print(f"✓ Doctor created: {doc['username']} / doctor@123")
    else:
        print(f"✓ Doctor {doc['username']} already exists")

# Create test patient users
patient_data = [
    {
        'username': 'patient1',
        'email': 'patient1@test.com',
        'password': 'patient@123',
        'first_name': 'Michael',
        'last_name': 'Brown',
        'date_of_birth': '1985-05-15',
        'blood_group': 'O+',
    },
    {
        'username': 'patient2',
        'email': 'patient2@test.com',
        'password': 'patient@123',
        'first_name': 'Emma',
        'last_name': 'Wilson',
        'date_of_birth': '1990-08-22',
        'blood_group': 'A+',
    },
]

for pat in patient_data:
    if not User.objects.filter(username=pat['username']).exists():
        user = User.objects.create_user(
            username=pat['username'],
            email=pat['email'],
            password=pat['password'],
            first_name=pat['first_name'],
            last_name=pat['last_name'],
        )
        UserProfile.objects.create(user=user, role='patient', phone='5551234567')
        PatientProfile.objects.create(
            user=user,
            date_of_birth=pat['date_of_birth'],
            blood_group=pat['blood_group'],
        )
        print(f"✓ Patient created: {pat['username']} / patient@123")
    else:
        print(f"✓ Patient {pat['username']} already exists")

# Create test receptionist user
if not User.objects.filter(username='receptionist').exists():
    user = User.objects.create_user(
        username='receptionist',
        email='receptionist@hospital.com',
        password='receptionist@123',
        first_name='Reception',
        last_name='Staff',
    )
    UserProfile.objects.create(user=user, role='receptionist', phone='5551111111')
    print("✓ Receptionist created: receptionist / receptionist@123")
else:
    print("✓ Receptionist already exists")

print("\n=== Test Users Created Successfully ===")
print("\nLogin Credentials:")
print("├─ Admin: admin / admin@123")
print("├─ Doctor: dr_smith / doctor@123")
print("├─ Doctor: dr_jones / doctor@123")
print("├─ Patient: patient1 / patient@123")
print("├─ Patient: patient2 / patient@123")
print("└─ Receptionist: receptionist / receptionist@123")
