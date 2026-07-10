"""
Hotel Management System — Forms
================================
Django forms for authentication, booking, profiles, admin CRUD,
and all user-facing interactions.
"""

from django import forms
from django.contrib.auth.models import User
from django.contrib.auth.forms import AuthenticationForm, UserCreationForm
from django.core.exceptions import ValidationError
from django.utils import timezone
from .models import (
    CustomerProfile, Room, RoomCategory, Booking, Review, ContactMessage,
    Staff, Gallery, RestaurantMenu, Offer, FAQ, WebsiteSettings, HotelEvent,
    Testimonial, Payment
)


# =============================================================================
# AUTHENTICATION FORMS
# =============================================================================

class LoginForm(AuthenticationForm):
    """Custom login form with Bootstrap styling."""
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username or Email',
            'id': 'login-username',
            'autocomplete': 'username',
        })
    )
    password = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password',
            'id': 'login-password',
            'autocomplete': 'current-password',
        })
    )


class RegisterForm(UserCreationForm):
    """Registration form with extended fields and Bootstrap styling."""
    first_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'First Name',
        })
    )
    last_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Last Name',
        })
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Email Address',
        })
    )
    phone = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Phone Number',
        })
    )
    username = forms.CharField(
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Username',
        })
    )
    password1 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Password',
        })
    )
    password2 = forms.CharField(
        widget=forms.PasswordInput(attrs={
            'class': 'form-control',
            'placeholder': 'Confirm Password',
        })
    )

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'username', 'email', 'password1', 'password2']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if User.objects.filter(email=email).exists():
            raise ValidationError('An account with this email already exists.')
        return email

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if User.objects.filter(username=username).exists():
            raise ValidationError('This username is already taken. Please choose another.')
        return username

    def clean_password1(self):
        password = self.cleaned_data.get('password1')
        if len(password) < 8:
            raise ValidationError("Password must be at least 8 characters long.")
        if not any(char.isdigit() for char in password):
            raise ValidationError("Password must contain at least one number.")
        if not any(char.isalpha() for char in password):
            raise ValidationError("Password must contain at least one letter.")
        return password


# =============================================================================
# BOOKING FORM
# =============================================================================

class BookingForm(forms.ModelForm):
    """Room booking form with date validation and guest details."""
    check_in = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'id': 'check-in-date',
        })
    )
    check_out = forms.DateField(
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
            'id': 'check-out-date',
        })
    )
    adults = forms.IntegerField(
        min_value=1, max_value=10,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'value': '1',
        })
    )
    children = forms.IntegerField(
        min_value=0, max_value=5, required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'value': '0',
        })
    )
    special_request = forms.CharField(
        required=False,
        widget=forms.Textarea(attrs={
            'class': 'form-control',
            'rows': 3,
            'placeholder': 'Any special requests? (e.g., extra pillows, late check-in)',
        })
    )
    coupon_code = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter promo code',
        })
    )

    class Meta:
        model = Booking
        fields = ['check_in', 'check_out', 'adults', 'children', 'special_request', 'coupon_code']

    def clean(self):
        cleaned_data = super().clean()
        check_in = cleaned_data.get('check_in')
        check_out = cleaned_data.get('check_out')
        today = timezone.now().date()

        if check_in and check_in < today:
            raise ValidationError({'check_in': 'Check-in date cannot be in the past.'})
        if check_out and check_in and check_out <= check_in:
            raise ValidationError({'check_out': 'Check-out date must be after check-in date.'})
        if check_in and check_out and (check_out - check_in).days > 30:
            raise ValidationError({'check_out': 'Maximum stay is 30 days.'})

        return cleaned_data


# =============================================================================
# PROFILE FORM
# =============================================================================

class UserProfileForm(forms.ModelForm):
    """User basic info form."""
    first_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    last_name = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control'})
    )

    class Meta:
        model = User
        fields = ['first_name', 'last_name', 'email']


class CustomerProfileForm(forms.ModelForm):
    """Extended customer profile form."""
    class Meta:
        model = CustomerProfile
        fields = [
            'phone', 'address', 'city', 'state', 'country', 'zip_code',
            'gender', 'date_of_birth', 'avatar', 'id_proof_type',
            'id_proof_number', 'newsletter_subscribed'
        ]
        widgets = {
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2, 'placeholder': 'Address'}),
            'city': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'City'}),
            'state': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'State'}),
            'country': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Country'}),
            'zip_code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ZIP Code'}),
            'gender': forms.Select(attrs={'class': 'form-select'}),
            'date_of_birth': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'avatar': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'id_proof_type': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., Aadhar, Passport'}),
            'id_proof_number': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'ID Number'}),
            'newsletter_subscribed': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


# =============================================================================
# REVIEW FORM
# =============================================================================

class ReviewForm(forms.ModelForm):
    """Room review and rating form."""
    rating = forms.IntegerField(
        min_value=1, max_value=5,
        widget=forms.HiddenInput(attrs={'id': 'review-rating'})
    )

    class Meta:
        model = Review
        fields = ['rating', 'title', 'comment']
        widgets = {
            'title': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Review Title (optional)',
            }),
            'comment': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Share your experience...',
            }),
        }


# =============================================================================
# CONTACT FORM
# =============================================================================

class ContactForm(forms.ModelForm):
    """Contact us form with validation."""
    class Meta:
        model = ContactMessage
        fields = ['name', 'email', 'phone', 'subject', 'message']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Your Name'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Your Email'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone (optional)'}),
            'subject': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Subject'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Your Message'}),
        }


# =============================================================================
# ADMIN — ROOM FORM
# =============================================================================

class RoomForm(forms.ModelForm):
    """Admin form for creating and editing rooms."""
    class Meta:
        model = Room
        fields = [
            'room_number', 'name', 'slug', 'category', 'description', 'short_description',
            'price', 'discount_price', 'capacity_adults', 'capacity_children',
            'floor', 'size', 'bed_type', 'bathroom',
            'ac', 'tv', 'wifi', 'mini_bar', 'balcony', 'sea_view',
            'room_service', 'laundry', 'safe_box', 'coffee_maker',
            'jacuzzi', 'swimming_pool_access', 'gym_access', 'spa_access',
            'breakfast_included', 'parking',
            'status', 'is_active', 'featured', 'main_image',
        ]
        widgets = {
            'room_number': forms.TextInput(attrs={'class': 'form-control'}),
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'slug': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'short_description': forms.TextInput(attrs={'class': 'form-control'}),
            'price': forms.NumberInput(attrs={'class': 'form-control'}),
            'discount_price': forms.NumberInput(attrs={'class': 'form-control'}),
            'capacity_adults': forms.NumberInput(attrs={'class': 'form-control'}),
            'capacity_children': forms.NumberInput(attrs={'class': 'form-control'}),
            'floor': forms.NumberInput(attrs={'class': 'form-control'}),
            'size': forms.NumberInput(attrs={'class': 'form-control'}),
            'bed_type': forms.Select(attrs={'class': 'form-select'}),
            'bathroom': forms.NumberInput(attrs={'class': 'form-control'}),
            'status': forms.Select(attrs={'class': 'form-select'}),
            'main_image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }


class RoomCategoryForm(forms.ModelForm):
    """Admin form for room categories."""
    class Meta:
        model = RoomCategory
        fields = ['name', 'slug', 'description', 'base_price', 'image', 'icon', 'is_active', 'order']
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'slug': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'base_price': forms.NumberInput(attrs={'class': 'form-control'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'icon': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g., bi-building'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
        }


# =============================================================================
# ADMIN — STAFF, GALLERY, MENU, OFFER, FAQ, SETTINGS FORMS
# =============================================================================

class StaffForm(forms.ModelForm):
    """Admin form for managing staff."""
    class Meta:
        model = Staff
        fields = ['employee_id', 'department', 'position', 'phone', 'salary', 'shift', 'image', 'is_active', 'bio']
        widgets = {
            'employee_id': forms.TextInput(attrs={'class': 'form-control'}),
            'department': forms.Select(attrs={'class': 'form-select'}),
            'position': forms.TextInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'salary': forms.NumberInput(attrs={'class': 'form-control'}),
            'shift': forms.Select(attrs={'class': 'form-select'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'bio': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class GalleryForm(forms.ModelForm):
    """Admin form for gallery images."""
    class Meta:
        model = Gallery
        fields = ['title', 'image', 'image_url', 'category', 'description', 'featured', 'order', 'is_active']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'image_url': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'Or enter image URL'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class MenuItemForm(forms.ModelForm):
    """Admin form for restaurant menu items."""
    class Meta:
        model = RestaurantMenu
        fields = [
            'name', 'category', 'description', 'price', 'image', 'image_url',
            'vegetarian', 'spicy_level', 'is_available', 'is_popular', 'preparation_time', 'order'
        ]
        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control'}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'price': forms.NumberInput(attrs={'class': 'form-control'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'image_url': forms.URLInput(attrs={'class': 'form-control'}),
            'spicy_level': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 5}),
            'preparation_time': forms.NumberInput(attrs={'class': 'form-control'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class OfferForm(forms.ModelForm):
    """Admin form for promotional offers."""
    class Meta:
        model = Offer
        fields = [
            'title', 'code', 'description', 'discount_type', 'discount_value',
            'min_booking_amount', 'max_discount', 'valid_from', 'valid_until',
            'usage_limit', 'is_active', 'image'
        ]
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control'}),
            'code': forms.TextInput(attrs={'class': 'form-control text-uppercase'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'discount_type': forms.Select(attrs={'class': 'form-select'}),
            'discount_value': forms.NumberInput(attrs={'class': 'form-control'}),
            'min_booking_amount': forms.NumberInput(attrs={'class': 'form-control'}),
            'max_discount': forms.NumberInput(attrs={'class': 'form-control'}),
            'valid_from': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'valid_until': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'usage_limit': forms.NumberInput(attrs={'class': 'form-control'}),
            'image': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }


class FAQForm(forms.ModelForm):
    """Admin form for FAQ entries."""
    class Meta:
        model = FAQ
        fields = ['question', 'answer', 'category', 'order', 'is_active']
        widgets = {
            'question': forms.TextInput(attrs={'class': 'form-control'}),
            'answer': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'category': forms.Select(attrs={'class': 'form-select'}),
            'order': forms.NumberInput(attrs={'class': 'form-control'}),
        }


class WebsiteSettingsForm(forms.ModelForm):
    """Admin form for website settings."""
    class Meta:
        model = WebsiteSettings
        fields = [
            'site_name', 'tagline', 'logo', 'favicon', 'phone', 'email', 'address', 'about',
            'check_in_time', 'check_out_time', 'tax_percentage',
            'facebook', 'twitter', 'instagram', 'youtube', 'linkedin',
            'google_map_embed', 'latitude', 'longitude',
            'meta_title', 'meta_description', 'meta_keywords',
        ]
        widgets = {
            'site_name': forms.TextInput(attrs={'class': 'form-control'}),
            'tagline': forms.TextInput(attrs={'class': 'form-control'}),
            'logo': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'favicon': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'phone': forms.TextInput(attrs={'class': 'form-control'}),
            'email': forms.EmailInput(attrs={'class': 'form-control'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'about': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
            'check_in_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'check_out_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'tax_percentage': forms.NumberInput(attrs={'class': 'form-control'}),
            'facebook': forms.URLInput(attrs={'class': 'form-control'}),
            'twitter': forms.URLInput(attrs={'class': 'form-control'}),
            'instagram': forms.URLInput(attrs={'class': 'form-control'}),
            'youtube': forms.URLInput(attrs={'class': 'form-control'}),
            'linkedin': forms.URLInput(attrs={'class': 'form-control'}),
            'google_map_embed': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'latitude': forms.NumberInput(attrs={'class': 'form-control'}),
            'longitude': forms.NumberInput(attrs={'class': 'form-control'}),
            'meta_title': forms.TextInput(attrs={'class': 'form-control'}),
            'meta_description': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
            'meta_keywords': forms.TextInput(attrs={'class': 'form-control'}),
        }


class PaymentForm(forms.ModelForm):
    """Payment processing form."""
    class Meta:
        model = Payment
        fields = ['method', 'transaction_id', 'notes']
        widgets = {
            'method': forms.Select(attrs={'class': 'form-select'}),
            'transaction_id': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Transaction ID'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 2}),
        }


class NewsletterForm(forms.Form):
    """Newsletter subscription form."""
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={
            'class': 'form-control',
            'placeholder': 'Enter your email address',
        })
    )


class SearchForm(forms.Form):
    """Room search form for the homepage and rooms page."""
    check_in = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
        })
    )
    check_out = forms.DateField(
        required=False,
        widget=forms.DateInput(attrs={
            'class': 'form-control',
            'type': 'date',
        })
    )
    guests = forms.IntegerField(
        required=False,
        widget=forms.NumberInput(attrs={
            'class': 'form-control',
            'placeholder': 'Guests',
            'min': 1,
        })
    )
    category = forms.ModelChoiceField(
        required=False,
        queryset=RoomCategory.objects.filter(is_active=True),
        empty_label='All Categories',
        widget=forms.Select(attrs={'class': 'form-select'})
    )
