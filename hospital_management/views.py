from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.contrib import messages
from django.http import HttpResponse
from patients.models import Patient
from patients.forms import PatientForm
from doctors.models import Doctor
from doctors.forms import DoctorForm
from appointments.models import Appointment
from medical_records.models import MedicalRecord
from billing.models import Invoice
from users.models import UserProfile, DoctorProfile, PatientProfile
from datetime import datetime, timedelta

def login_view(request):
    """Handle user login with role-based redirect"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f'Welcome, {user.get_full_name() or username}!')
            return redirect('dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    
    return render(request, 'login.html')

def logout_view(request):
    """Handle user logout"""
    logout(request)
    messages.success(request, 'You have been logged out successfully.')
    return redirect('login')

@login_required(login_url='login')
def dashboard(request):
    """Route to appropriate dashboard based on user role"""
    try:
        # Ensure user has a profile
        if not hasattr(request.user, 'profile'):
            messages.error(request, 'User profile not found. Please contact administrator.')
            return redirect('logout')
        
        profile = request.user.profile
        role = profile.role
        
        if role == 'admin':
            return redirect('admin_dashboard')
        elif role == 'doctor':
            return redirect('doctor_dashboard')
        elif role == 'patient':
            return redirect('patient_dashboard')
        elif role == 'receptionist':
            return redirect('receptionist_dashboard')
        else:
            messages.error(request, f'Unknown role: {role}')
            return redirect('logout')
    except UserProfile.DoesNotExist:
        messages.error(request, 'User profile not found. Please contact administrator.')
        return redirect('logout')
    except Exception as e:
        messages.error(request, f'Error loading dashboard: {str(e)}')
        return redirect('logout')

@login_required(login_url='login')
def admin_dashboard(request):
    """Admin dashboard"""
    if request.user.profile.role != 'admin':
        messages.error(request, 'Unauthorized access.')
        return redirect('dashboard')
    
    patients_count = User.objects.filter(profile__role='patient').count()
    doctors_count = User.objects.filter(profile__role='doctor').count()
    appointments_count = Appointment.objects.count()
    total_billing = sum(inv.total_amount for inv in Invoice.objects.all())
    
    recent_appointments = Appointment.objects.all()[:5]
    
    context = {
        'patients_count': patients_count,
        'doctors_count': doctors_count,
        'appointments_count': appointments_count,
        'total_billing': total_billing,
        'recent_appointments': recent_appointments,
    }
    return render(request, 'admin_dashboard.html', context)

@login_required(login_url='login')
def doctor_dashboard(request):
    """Doctor dashboard"""
    if request.user.profile.role != 'doctor':
        messages.error(request, 'Unauthorized access.')
        return redirect('dashboard')
    
    today = datetime.now().date()
    
    today_appointments = Appointment.objects.filter(
        doctor=request.user,
        appointment_date=today
    ).order_by('appointment_time')
    
    upcoming_appointments = Appointment.objects.filter(
        doctor=request.user,
        appointment_date__gte=today,
        status='scheduled'
    ).order_by('appointment_date', 'appointment_time')[:10]
    
    total_patients = Appointment.objects.filter(
        doctor=request.user,
        status__in=['completed', 'scheduled']
    ).values('patient').distinct().count()
    
    context = {
        'today_appointments': today_appointments,
        'upcoming_appointments': upcoming_appointments,
        'total_patients': total_patients,
    }
    return render(request, 'doctor_dashboard.html', context)

@login_required(login_url='login')
def patient_dashboard(request):
    """Patient dashboard"""
    if request.user.profile.role != 'patient':
        messages.error(request, 'Unauthorized access.')
        return redirect('dashboard')
    
    upcoming_appointments = Appointment.objects.filter(
        patient=request.user,
        appointment_date__gte=datetime.now().date(),
        status='scheduled'
    ).order_by('appointment_date', 'appointment_time')
    
    past_appointments = Appointment.objects.filter(
        patient=request.user,
        status='completed'
    ).order_by('-appointment_date')[:5]
    
    medical_records = MedicalRecord.objects.filter(patient=request.user).order_by('-record_date')[:5]
    
    pending_invoices = Invoice.objects.filter(
        patient=request.user,
        payment_status__in=['pending', 'overdue']
    )
    
    total_due = sum(inv.total_amount - inv.paid_amount for inv in pending_invoices)
    
    context = {
        'upcoming_appointments': upcoming_appointments,
        'past_appointments': past_appointments,
        'medical_records': medical_records,
        'pending_invoices': pending_invoices,
        'total_due': total_due,
    }
    return render(request, 'patient_dashboard.html', context)

@login_required(login_url='login')
def receptionist_dashboard(request):
    """Receptionist dashboard"""
    if request.user.profile.role != 'receptionist':
        messages.error(request, 'Unauthorized access.')
        return redirect('dashboard')
    
    today = datetime.now().date()
    upcoming_appointments = Appointment.objects.filter(
        appointment_date__gte=today,
        status='scheduled'
    ).order_by('appointment_date', 'appointment_time')[:10]
    
    pending_invoices = Invoice.objects.filter(
        payment_status__in=['pending', 'overdue']
    ).count()
    
    context = {
        'upcoming_appointments': upcoming_appointments,
        'pending_invoices': pending_invoices,
    }
    return render(request, 'receptionist_dashboard.html', context)

def home(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    return redirect('login')

@login_required(login_url='login')
def patients(request):
    # Handle POST request for creating new patient
    if request.method == 'POST':
        try:
            username = request.POST.get('username')
            email = request.POST.get('email')
            first_name = request.POST.get('first_name')
            last_name = request.POST.get('last_name')
            password = request.POST.get('password')
            phone = request.POST.get('phone', '')
            blood_group = request.POST.get('blood_group', '')
            allergies = request.POST.get('allergies', '')
            
            # Validate required fields
            if not all([username, email, first_name, last_name, password]):
                messages.error(request, 'Please fill in all required fields.')
                return redirect('patients')
            
            # Check if username already exists
            if User.objects.filter(username=username).exists():
                messages.error(request, 'Username already exists.')
                return redirect('patients')
            
            if User.objects.filter(email=email).exists():
                messages.error(request, 'Email already registered.')
                return redirect('patients')
            
            # Create user
            user = User.objects.create_user(
                username=username,
                email=email,
                first_name=first_name,
                last_name=last_name,
                password=password
            )
            
            # Create user profile with patient role
            from users.models import UserProfile
            UserProfile.objects.create(
                user=user,
                role='patient',
                phone=phone
            )
            
            # Create patient profile
            from users.models import PatientProfile
            PatientProfile.objects.create(
                user=user,
                blood_group=blood_group,
                allergies=allergies
            )
            
            messages.success(request, f'Patient {first_name} {last_name} created successfully!')
            return redirect('patients')
            
        except Exception as e:
            messages.error(request, f'Error creating patient: {str(e)}')
            return redirect('patients')
    
    # Get all patients using role-based system
    patients_list = User.objects.filter(profile__role='patient').select_related('profile', 'patient_profile')
    
    context = {
        'patients': patients_list,
    }
    return render(request, 'patients.html', context)

@login_required(login_url='login')
def doctors(request):
    # Handle POST request for creating new doctor
    if request.method == 'POST':
        try:
            username = request.POST.get('username')
            email = request.POST.get('email')
            first_name = request.POST.get('first_name')
            last_name = request.POST.get('last_name')
            password = request.POST.get('password')
            phone = request.POST.get('phone', '')
            specialty = request.POST.get('specialty')
            license_number = request.POST.get('license_number')
            experience = request.POST.get('experience')
            consultation_fee = request.POST.get('consultation_fee')
            
            # Validate required fields
            if not all([username, email, first_name, last_name, password, specialty, license_number, experience, consultation_fee]):
                messages.error(request, 'Please fill in all required fields.')
                return redirect('doctors')
            
            # Check if username already exists
            if User.objects.filter(username=username).exists():
                messages.error(request, 'Username already exists.')
                return redirect('doctors')
            
            if User.objects.filter(email=email).exists():
                messages.error(request, 'Email already registered.')
                return redirect('doctors')
            
            # Create user
            user = User.objects.create_user(
                username=username,
                email=email,
                first_name=first_name,
                last_name=last_name,
                password=password
            )
            
            # Create user profile with doctor role
            from users.models import UserProfile
            UserProfile.objects.create(
                user=user,
                role='doctor',
                phone=phone
            )
            
            # Create doctor profile
            from users.models import DoctorProfile
            from decimal import Decimal
            DoctorProfile.objects.create(
                user=user,
                specialty=specialty,
                license_number=license_number,
                experience=int(experience),
                consultation_fee=Decimal(consultation_fee)
            )
            
            messages.success(request, f'Doctor {first_name} {last_name} created successfully!')
            return redirect('doctors')
            
        except Exception as e:
            messages.error(request, f'Error creating doctor: {str(e)}')
            return redirect('doctors')
    
    # Get all doctors using role-based system
    doctors_list = User.objects.filter(profile__role='doctor').select_related('profile', 'doctor_profile')
    
    context = {
        'doctors': doctors_list,
    }
    return render(request, 'doctors.html', context)

@login_required(login_url='login')
def appointments(request):
    if request.method == 'POST':
        try:
            patient_id = request.POST.get('patient')
            doctor_id = request.POST.get('doctor')
            appointment_date = request.POST.get('appointment_date')
            appointment_time = request.POST.get('appointment_time')
            appointment_type = request.POST.get('appointment_type')
            reason = request.POST.get('reason', '')
            notes = request.POST.get('notes', '')
            
            # Validate inputs
            if not all([patient_id, doctor_id, appointment_date, appointment_time, appointment_type]):
                messages.error(request, 'Please fill in all required fields.')
                return redirect('appointments')
            
            patient = User.objects.get(id=patient_id)
            doctor = User.objects.get(id=doctor_id)
            
            # Create appointment
            appointment = Appointment.objects.create(
                patient=patient,
                doctor=doctor,
                appointment_date=appointment_date,
                appointment_time=appointment_time,
                appointment_type=appointment_type,
                reason=reason,
                notes=notes,
                status='scheduled',
                created_by=request.user
            )
            
            messages.success(request, f'Appointment scheduled successfully for {appointment_date} at {appointment_time}!')
            return redirect('appointments')
        except User.DoesNotExist:
            messages.error(request, 'Patient or Doctor not found.')
            return redirect('appointments')
        except Exception as e:
            messages.error(request, f'Error creating appointment: {str(e)}')
            return redirect('appointments')
    
    # GET request - show appointments list
    if request.user.profile.role == 'doctor':
        appointments_list = Appointment.objects.filter(doctor=request.user)
    elif request.user.profile.role == 'patient':
        appointments_list = Appointment.objects.filter(patient=request.user)
    else:
        appointments_list = Appointment.objects.all()
    
    patients_list = User.objects.filter(profile__role='patient')
    doctors_list = User.objects.filter(profile__role='doctor')
    
    context = {
        'appointments': appointments_list,
        'patients': patients_list,
        'doctors': doctors_list,
    }
    return render(request, 'appointments.html', context)

@login_required(login_url='login')
def billing(request):
    # Handle POST request for creating invoices
    if request.method == 'POST':
        try:
            from decimal import Decimal
            
            patient_id = request.POST.get('patient')
            due_date = request.POST.get('due_date')
            consultation_fee = request.POST.get('total_amount', '0')
            payment_status = request.POST.get('payment_status', 'pending')
            description = request.POST.get('description', '')
            
            # Validate inputs
            if not all([patient_id, due_date, consultation_fee]):
                messages.error(request, 'Please fill in all required fields.')
                return redirect('billing')
            
            patient = User.objects.get(id=patient_id)
            
            # Convert consultation_fee to Decimal
            try:
                consultation_fee = Decimal(consultation_fee)
                if consultation_fee <= 0:
                    messages.error(request, 'Amount must be greater than 0.')
                    return redirect('billing')
            except:
                messages.error(request, 'Invalid amount format.')
                return redirect('billing')
            
            # Generate invoice number
            last_invoice = Invoice.objects.order_by('-id').first()
            if last_invoice and last_invoice.invoice_number:
                try:
                    last_number = int(last_invoice.invoice_number.split('-')[-1])
                    new_number = f"INV-{last_number + 1:05d}"
                except:
                    new_number = "INV-00001"
            else:
                new_number = "INV-00001"
            
            # Create invoice - consultation_fee will be used to calculate total_amount
            invoice = Invoice.objects.create(
                patient=patient,
                invoice_number=new_number,
                due_date=due_date,
                consultation_fee=consultation_fee,
                payment_status=payment_status,
                description=description,
                created_by=request.user
            )
            
            messages.success(request, f'Invoice {new_number} created successfully for Rs. {consultation_fee}!')
            return redirect('billing')
        except User.DoesNotExist:
            messages.error(request, 'Patient not found.')
            return redirect('billing')
        except Exception as e:
            messages.error(request, f'Error creating invoice: {str(e)}')
            return redirect('billing')
    
    if request.user.profile.role == 'patient':
        invoices = Invoice.objects.filter(patient=request.user)
    else:
        invoices = Invoice.objects.all()
    
    patients_list = User.objects.filter(profile__role='patient')
    
    total_revenue = sum(inv.paid_amount for inv in invoices)
    pending_invoices = invoices.filter(payment_status__in=['pending', 'overdue']).count()
    average_bill = sum(inv.total_amount for inv in invoices) / max(invoices.count(), 1)
    
    context = {
        'invoices': invoices,
        'patients': patients_list,
        'total_revenue': total_revenue,
        'pending_invoices': pending_invoices,
        'average_bill': average_bill,
    }
    return render(request, 'billing.html', context)

@login_required(login_url='login')
def medical_records(request):
    if request.user.profile.role == 'patient':
        records = MedicalRecord.objects.filter(patient=request.user)
    elif request.user.profile.role == 'doctor':
        records = MedicalRecord.objects.filter(doctor=request.user)
    else:
        records = MedicalRecord.objects.all()
    
    patients_list = User.objects.filter(profile__role='patient')
    doctors_list = User.objects.filter(profile__role='doctor')
    
    context = {
        'records': records,
        'patients': patients_list,
        'doctors': doctors_list,
    }
    return render(request, 'medical_records.html', context)
