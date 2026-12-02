from django.shortcuts import render, redirect
from django.core.exceptions import ValidationError
from .models import StallList

def menu(request):
    if not request.user.is_authenticated:
        return redirect("/home")
    email    = request.user.email
    username = request.user.username
    return render(request, "stall/menu.html", {"email" : email, "username" : username})

desc_message = ""
desc_message_hidden = "hidden"
banner_message = "Drag and drop here or click the upload button."
logo_message = "Drag and drop here or click the upload button."

def description(request):
    global desc_message, desc_message_hidden, banner_message, logo_message
    if not request.user.is_authenticated:
        return redirect("/home")
    email    = request.user.email
    username = request.user.username
    data = StallList.objects.get(user=request.user)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "edit_desc":
            content = request.POST.get("text_desc", "")
            cleaned = content.strip()
            if cleaned:
                desc_message_hidden = "hidden"
                desc_message = ""
                data.stall_desc = cleaned
                data.save()
            else:
                desc_message_hidden = ""
                desc_message = "Description can not be empty."
        elif action == "edit_banner":
            uploaded_file = request.FILES.get("banner_file")
            if not uploaded_file:
                banner_message = "No banner file received, please try again."
            else:
                try:
                    data.stall_banner = uploaded_file
                    data.save()
                    banner_message = "Drag and drop here or click the upload button."
                except ValidationError:
                    banner_message = "Banner must be an image."
        elif action == "edit_logo":
            uploaded_file = request.FILES.get("logo_file")
            if not uploaded_file:
                banner_message = "No logo file received, please try again."
            else:
                try:
                    data.stall_logo = uploaded_file
                    data.save()
                    banner_message = "Drag and drop here or click the upload button."
                except ValidationError:
                    banner_message = "Banner must be an image"

    return render(request, "stall/description.html", {
        "email" : email, "username" : username, "description" : data.stall_desc,
        "desc_message" : desc_message, "desc_message_show" : desc_message_hidden,
        "banner_message" : banner_message, "logo_message" : logo_message,
        "banner_image" : data.stall_banner, "logo_image" : data.stall_logo
    })

def new(request):
    global desc_message, desc_message_hidden, banner_message, logo_message
    if not request.user.is_authenticated:
        return redirect("/home")
    email    = request.user.email
    username = request.user.username
    data = StallList.objects.get(user=request.user)
    if request.method == "POST":
        action = request.POST.get("action")
        if action == "edit_desc":
            content = request.POST.get("text_desc", "")
            cleaned = content.strip()
            if cleaned:
                desc_message_hidden = "hidden"
                desc_message = ""
                data.stall_desc = cleaned
                data.save()
            else:
                desc_message_hidden = ""
                desc_message = "Description can not be empty."
        elif action == "edit_banner":
            uploaded_file = request.FILES.get("banner_file")
            if not uploaded_file:
                banner_message = "No banner file received, please try again."
            else:
                try:
                    data.stall_banner = uploaded_file
                    data.save()
                    banner_message = "Drag and drop here or click the upload button."
                except ValidationError:
                    banner_message = "Banner must be an image."
        elif action == "edit_logo":
            uploaded_file = request.FILES.get("logo_file")
            if not uploaded_file:
                banner_message = "No logo file received, please try again."
            else:
                try:
                    data.stall_logo = uploaded_file
                    data.save()
                    banner_message = "Drag and drop here or click the upload button."
                except ValidationError:
                    banner_message = "Banner must be an image"

    return render(request, "stall/new.html", {
        "email" : email, "username" : username, "description" : data.stall_desc,
        "desc_message" : desc_message, "desc_message_show" : desc_message_hidden,
        "banner_message" : banner_message, "logo_message" : logo_message,
        "banner_image" : data.stall_banner, "logo_image" : data.stall_logo
    })

def index(request):
    return redirect("/stall/description")