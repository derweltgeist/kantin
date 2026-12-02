from django import forms
from .models import MenuList

class MenuListForm(forms.ModelForm):
    class Meta:
        model = MenuList
        fields = [
            "menu_title",
            "menu_desc",
            "menu_photo",
            "stock",
            "price",
        ]
        widgets = {
            "menu_title": forms.TextInput(attrs={"placeholder": "e.g. Nasi Goreng Spesial"}),
            "menu_desc": forms.Textarea(attrs={"rows": 3, "placeholder": "Short description of the menu item."}),
            "stock": forms.NumberInput(attrs={"min": 0}),
            "price": forms.NumberInput(attrs={"min": "0"}),
        }