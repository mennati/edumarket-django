from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.contrib.auth.models import User
from .models import Order


class SignUpForm(UserCreationForm):
    email = forms.EmailField(required=True, label="نشانی ایمیل")
    username = forms.CharField(label="نام کاربری", help_text="حداکثر ۱۵۰ نویسه؛ فقط حروف، عدد و نشانه‌های مجاز.")
    password1 = forms.CharField(label="گذرواژه", strip=False, widget=forms.PasswordInput,
                                help_text="از گذرواژه‌ای قوی و غیرقابل حدس استفاده کنید.")
    password2 = forms.CharField(label="تکرار گذرواژه", strip=False, widget=forms.PasswordInput,
                                help_text="برای اطمینان، گذرواژه را دوباره وارد کنید.")

    class Meta:
        model = User
        fields = ("username", "email", "password1", "password2")
        labels = {"username": "نام کاربری", "email": "نشانی ایمیل"}


class CheckoutForm(forms.ModelForm):
    class Meta:
        model = Order
        fields = ("full_name", "phone", "address")
        widgets = {"address": forms.Textarea(attrs={"rows": 3, "placeholder": "استان، شهر، خیابان، کوچه و پلاک"})}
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
