from django.shortcuts import render, redirect

def description(request):
    if not request.user.is_authenticated:
        return redirect("/home")
    email    = request.user.email
    username = request.user.username
    return render(request, "stall/description.html", {"email" : email, "username" : username})

def index(request):
    return redirect("/stall/description")