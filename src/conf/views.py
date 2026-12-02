from django.shortcuts import render, redirect
from django.contrib.auth import login, get_user_model, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib.auth.tokens import default_token_generator
from django.utils.encoding import force_str
from django.utils.http import urlsafe_base64_decode

from .forms import SignupForm, LoginForm, DeleteForm, verify_email
from src.stall.models import StallList

User = get_user_model()

signup_message = "Check your email to activate your account, do not forget to check spam. The activation link expires in one hour, click the button below to resend."
signup_resent_counter = 1

def signup(request):
    global signup_message, signup_resent_counter
    if request.user.is_authenticated:
        return redirect("/home")
    status = "hidden"
    form = SignupForm()
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "signup":
            form = SignupForm(request.POST)
            if form.is_valid():
                user = form.save(commit=False)
                user.is_active = False
                user.save()
                verify_email(request, user, "activate")
                status = ""
        elif action == "resend":
            email    = request.POST.get("email", "").strip()
            username = request.POST.get("username", "").strip()
            form = SignupForm(initial={"email": email, "username": username})
            user = User.objects.filter(email__iexact=email, is_active=False).first()
            if user:
                verify_email(request, user, "activate")
                status = ""
                signup_message = f"Check your email to activate your account, do not forget to check spam. The activation link expires in one hour, click the button below to resend. Verification link has been resent ({signup_resent_counter}x)"
                signup_resent_counter += 1
    return render(request, "account/signup.html", {"form": form, "display" : status, "signup_message" : signup_message})

def login_website(request):
    if request.user.is_authenticated:
        return redirect("/home")  # replace with your target url name
    if request.method == "POST":
        form = LoginForm(request.POST)
        if form.is_valid():
            email    = form.cleaned_data.get("email")
            password = form.cleaned_data.get("password")
            user = authenticate(username=email, password=password)
            if user is None:
                form.add_error(None, "Invalid email and/or password.")
            else:
                login(request, user)
                return redirect("home")
        else:
            form.add_error(None, "An internal error has occured.")
    else:
        form = LoginForm()

    return render(request, "account/login.html", {"form": form})

def activate(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        if user.is_active:
            redirect('/home')
        else:
            user.is_active = True
            user.save(update_fields=["is_active"])
            user.backend = "django.contrib.auth.backends.ModelBackend"
            login(request, user)
            request.session["newly_activated"] = True
            return redirect('/account/setup')

    return render(request, "account/invalid.html", status=400)

@login_required
def setup(request):
    if not request.session.get("newly_activated"):
        return redirect("/home")    
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "customer":
            user = request.user
            user.user_type = "customer"
            user.save(update_fields=["user_type"])
            request.session.pop("newly_activated", False)
            return redirect("/customer")
        elif action == "stall":
            user = request.user
            user.user_type = "stall"
            user.save(update_fields=["user_type"])
            the_list = StallList(user=user)
            the_list.save()
            request.session.pop("newly_activated", False)
            return redirect("/stall")

    if request.user.is_authenticated:
        return render(request, "account/setup.html")
    else:
        return redirect("/home")

delete_button = "Delete"
counter = 1

@login_required
def settings(request):
    delete_message = ""
    delete_hidden  = "hidden"
    global delete_button, counter
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "logout":
            logout(request)
            return redirect("home")
        elif action == "delete":
            verify_email(request, request.user, "delete")
            if delete_button == "Resend":
                delete_message = f"Check your email for the verification link, as well as the spam folder if required. Verification link has been resent to your email ({counter}x)"
                counter += 1
            else:
                delete_message = "Check your email for the verification link, as well as the spam folder if required."
            delete_hidden  = ""
            delete_button  = "Resend"

    return render(request, "account/settings.html", {
        "delete_message" : delete_message, "delete_hidden" : delete_hidden, "delete_button" : delete_button})

def delete(request, uidb64, token):
    try:
        uid = force_str(urlsafe_base64_decode(uidb64))
        user = User.objects.get(pk=uid)
    except (TypeError, ValueError, OverflowError, User.DoesNotExist):
        user = None

    if user is not None and default_token_generator.check_token(user, token):
        request.session["delete_confirm"] = True
        return redirect('/account/delete_confirm')
    else:
        print("wtf")
        return redirect('/home')

@login_required
def confirm_delete(request):
    if not request.session.get("delete_confirm"):
        return redirect("/home")
    hidden  = "hidden"
    message = ""
    if request.method == "POST":
        form = DeleteForm(request.POST)
        if form.is_valid():
            password = form.cleaned_data.get("password")
            user     = request.user
            if user.check_password(password):
                logout(request)
                user.delete()
                request.session.pop("delete_confirm", False)
                return redirect("/home")
            else:
                message = "Invalid password."
                hidden  = ""
        else:
            form.add_error(None, "An internal error has occured.")
    return render(request, 'account/delete.html', {"form" : DeleteForm, "hidden" : hidden, "message" : message})
