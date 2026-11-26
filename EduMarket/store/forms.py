from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Order


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True, label="ایمیل")

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")
        labels = {"username": "نام کاربری"}


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ("full_name", "phone", "address")
        widgets = {"address": forms.Textarea(attrs={"rows": 3})}
        labels = {
            "full_name": "نام و نام خانوادگی",
            "phone": "شماره تماس",
            "address": "نشانی کامل",
        }

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        digits = phone.replace("+", "").replace("-", "").replace(" ", "")
        if not digits.isdigit() or len(digits) < 10:
            raise forms.ValidationError("شماره تماس معتبر وارد کنید.")
        return phone
