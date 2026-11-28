from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User

from .models import Order


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True, label="نشانی ایمیل", widget=forms.EmailInput(attrs={"autocomplete": "email"}))

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")
        labels = {"username": "نام کاربری"}
        widgets = {"username": forms.TextInput(attrs={"autocomplete": "username"})}

    def clean_email(self):
        email = self.cleaned_data["email"].strip().lower()
        if User.objects.filter(email__iexact=email).exists():
            raise forms.ValidationError("با این نشانی ایمیل قبلاً حسابی ساخته شده است.")
        return email


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ("full_name", "phone", "address")
        labels = {"full_name": "نام و نام خانوادگی", "phone": "شماره تماس", "address": "نشانی کامل"}
        widgets = {
            "full_name": forms.TextInput(attrs={"autocomplete": "name", "placeholder": "نام تحویل‌گیرنده"}),
            "phone": forms.TextInput(attrs={"autocomplete": "tel", "inputmode": "tel", "placeholder": "مثلاً 09123456789"}),
            "address": forms.Textarea(attrs={"rows": 4, "autocomplete": "street-address", "placeholder": "استان، شهر، خیابان، کوچه، پلاک و واحد"}),
        }

    def clean_phone(self):
        phone = self.cleaned_data["phone"].strip()
        normalized = phone.replace(" ", "").replace("-", "").replace("+", "")
        if not normalized.isdigit() or not 10 <= len(normalized) <= 15:
            raise forms.ValidationError("شماره تماس را با ۱۰ تا ۱۵ رقم وارد کنید.")
        return phone
