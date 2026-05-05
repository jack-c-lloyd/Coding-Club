from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.contrib import messages
from django.contrib.auth import authenticate, login
from django.contrib.auth.models import User
from .models import Passcode, Register
from datetime import date

def signup_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        email = request.POST.get('email', '').strip()
        password1 = request.POST.get('password1', '')
        password2 = request.POST.get('password2', '')

        if not username or not password1 or not password2:
            messages.error(request, 'All fields are required.')
        elif password1 != password2:
            messages.error(request, "Passwords did not match.")
        elif User.objects.filter(username=username).exists():
            messages.error(request, 'Username already taken.')
        else:
            user = User.objects.create_user(username=username, email=email, password=password1)
            user.save()
            login(request, user)
            messages.success(request, 'Account created; you are now logged in.')
            return redirect('accounts:dashboard')
    return render(request, 'accounts/signup.html')


def login_view(request):
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')

    if request.method == 'POST':
        username = request.POST.get('username', '').strip()
        password = request.POST.get('password', '')
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, 'Logged in successfully.')
            return redirect('accounts:dashboard')
        else:
            messages.error(request, 'Invalid username or password.')
    return render(request, 'accounts/login.html')

def index_view(request):
    """Root path: send authenticated users to dashboard otherwise to login."""
    if request.user.is_authenticated:
        return redirect('accounts:dashboard')
    return redirect('accounts:login')

@login_required
def dashboard_view(request):
    if request.method == 'POST':
        passcode = request.POST.get('passcode', '').strip()
        if passcode:
            today = date.today()
            try:
                todays_passcode = Passcode.objects.get(date=today)
                if passcode == todays_passcode.code:
                    _, created = Register.objects.get_or_create(user=request.user, date=today)
                    if created:
                        messages.success(request, 'Attendance registered for today.')
                    else:
                        messages.info(request, 'You are already registered for today.')
                else:
                    messages.error(request, 'Invalid passcode.')
            except Passcode.DoesNotExist:
                messages.error(request, 'No passcode set for today.')
        else:
            messages.error(request, 'Please enter a passcode.')

    # Get attendance data
    registers = Register.objects.filter(user=request.user).order_by('-date')
    count = registers.count()
    dates = [reg.date for reg in registers]

    context = {
        'count': count,
        'dates': dates,
    }

    return render(request, 'accounts/dashboard.html', context)


@user_passes_test(lambda u: u.is_staff)
def passcode_view(request):
    passcode = Passcode.get_or_create_today()
    context = {
        'passcode': passcode.code,
        'date': passcode.date,
    }
    return render(request, 'accounts/passcode.html', context)
