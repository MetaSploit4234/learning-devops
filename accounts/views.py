from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth.hashers import make_password, check_password
from .models import User  # your custom User model


def signup_view(request):
    if request.method == "POST":
        username = request.POST.get("username")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")

        # Password match check
        if password != confirm_password:
            messages.error(request, "Passwords do not match")
            return render(request, "accounts/signup.html")

        # Check uniqueness
        if User.objects.filter(username=username).exists():
            messages.error(request, "Username already exists")
            return render(request, "accounts/signup.html")
        if User.objects.filter(email=email).exists():
            messages.error(request, "Email already exists")
            return render(request, "accounts/signup.html")
        if User.objects.filter(phone=phone).exists():
            messages.error(request, "Phone number already exists")
            return render(request, "accounts/signup.html")

        # Create new user with hashed password
        User.objects.create(
            username=username,
            email=email,
            phone=phone,
            password=make_password(password)
        )

        messages.success(request, "Account created successfully. Please login.")
        return redirect("login")

    return render(request, "accounts/signup.html")


def login_view(request):
    if request.method == "POST":
        identifier = request.POST.get("identifier")  # can be email or phone
        password = request.POST.get("password")

        # Detect login type and fetch user
        try:
            if "@" in identifier:
                user = User.objects.get(email=identifier)
            else:
                user = User.objects.get(phone=identifier)
        except User.DoesNotExist:
            messages.error(request, "Invalid credentials")
            return render(request, "accounts/login.html")

        # Verify password
        if not check_password(password, user.password):
            messages.error(request, "Invalid credentials")
            return render(request, "accounts/login.html")

        # Store session info
        request.session["user_id"] = user.id
        request.session["username"] = user.username

        return redirect("dashboard")

    return render(request, "accounts/login.html")


def dashboard_view(request):
    # Protect dashboard for logged-in users only
    if not request.session.get("user_id"):
        messages.warning(request, "Please login to access the dashboard.")
        return redirect("login")
    
    context = {
        "username": request.session.get("username")
    }
    return render(request, "accounts/dashboard.html", context)


def logout_view(request):
    # Clear all session data
    request.session.flush()
    messages.success(request, "You have been logged out.")
    return redirect("login")


def home(request):
    # Optional public home page
    return render(request, "accounts/home.html")
