"""
Hotel Management System — Database Models
==========================================
Complete normalized database with 20 models for a production-ready
luxury hotel booking platform.
"""

import uuid
from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone


# =============================================================================
# WEBSITE SETTINGS (Singleton)
# =============================================================================

class WebsiteSettings(models.Model):
    """
    Singleton model for global website configuration.
    Stores site name, contact info, social links, and branding.
    """
    site_name = models.CharField(max_length=200, default='The Royal Grand Hotel')
    tagline = models.CharField(max_length=300, default='Experience Luxury Like Never Before')
    logo = models.ImageField(upload_to='settings/', blank=True, null=True)
    favicon = models.ImageField(upload_to='settings/', blank=True, null=True)
    phone = models.CharField(max_length=20, default='+91 98765 43210')
    email = models.EmailField(default='info@royalgrandhotel.com')
    address = models.TextField(default='123 Royal Avenue, Mumbai, Maharashtra 400001, India')
    about = models.TextField(default='Welcome to The Royal Grand Hotel, where luxury meets comfort.')
    check_in_time = models.TimeField(default='14:00')
    check_out_time = models.TimeField(default='12:00')
    tax_percentage = models.DecimalField(max_digits=5, decimal_places=2, default=18.00)
    
    # Social Links
    facebook = models.URLField(blank=True, default='')
    twitter = models.URLField(blank=True, default='')
    instagram = models.URLField(blank=True, default='')
    youtube = models.URLField(blank=True, default='')
    linkedin = models.URLField(blank=True, default='')
    
    # Map
    google_map_embed = models.TextField(blank=True, default='')
    latitude = models.DecimalField(max_digits=10, decimal_places=7, default=19.0760)
    longitude = models.DecimalField(max_digits=10, decimal_places=7, default=72.8777)
    
    # SEO
    meta_title = models.CharField(max_length=200, blank=True, default='')
    meta_description = models.TextField(blank=True, default='')
    meta_keywords = models.CharField(max_length=500, blank=True, default='')
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Website Settings'
        verbose_name_plural = 'Website Settings'

    def __str__(self):
        return self.site_name

    def save(self, *args, **kwargs):
        """Ensure only one instance exists (Singleton pattern)."""
        self.pk = 1
        super().save(*args, **kwargs)

    @classmethod
    def load(cls):
        """Load or create the singleton settings instance."""
        obj, created = cls.objects.get_or_create(pk=1)
        return obj


# =============================================================================
# CUSTOMER PROFILE
# =============================================================================

class CustomerProfile(models.Model):
    """
    Extended user profile for hotel customers.
    Stores personal details, preferences, and loyalty information.
    """
    GENDER_CHOICES = [
        ('M', 'Male'),
        ('F', 'Female'),
        ('O', 'Other'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='profile')
    phone = models.CharField(max_length=20, blank=True, default='')
    address = models.TextField(blank=True, default='')
    city = models.CharField(max_length=100, blank=True, default='')
    state = models.CharField(max_length=100, blank=True, default='')
    country = models.CharField(max_length=100, blank=True, default='India')
    zip_code = models.CharField(max_length=10, blank=True, default='')
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES, blank=True, default='')
    date_of_birth = models.DateField(blank=True, null=True)
    avatar = models.ImageField(upload_to='avatars/', blank=True, null=True)
    id_proof = models.ImageField(upload_to='id_proofs/', blank=True, null=True)
    id_proof_type = models.CharField(max_length=50, blank=True, default='')
    id_proof_number = models.CharField(max_length=50, blank=True, default='')
    loyalty_points = models.IntegerField(default=0)
    is_verified = models.BooleanField(default=False)
    dark_mode = models.BooleanField(default=False)
    newsletter_subscribed = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Customer Profile'
        verbose_name_plural = 'Customer Profiles'

    def __str__(self):
        return f"{self.user.get_full_name() or self.user.username}'s Profile"

    @property
    def full_name(self):
        return self.user.get_full_name() or self.user.username

    @property
    def avatar_url(self):
        if self.avatar:
            return self.avatar.url
        return 'https://ui-avatars.com/api/?name={}&background=1a3a6b&color=fff&size=200'.format(
            self.user.get_full_name() or self.user.username
        )


# =============================================================================
# ROOM CATEGORY
# =============================================================================

class RoomCategory(models.Model):
    """
    Room classification categories (e.g., Deluxe, Suite, Presidential).
    """
    name = models.CharField(max_length=100)
    slug = models.SlugField(unique=True)
    description = models.TextField(blank=True, default='')
    base_price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    image = models.ImageField(upload_to='categories/', blank=True, null=True)
    icon = models.CharField(max_length=50, blank=True, default='bi-building')
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Room Category'
        verbose_name_plural = 'Room Categories'
        ordering = ['order', 'name']

    def __str__(self):
        return self.name

    @property
    def room_count(self):
        return self.rooms.filter(is_active=True).count()

    @property
    def image_url(self):
        if self.image:
            return self.image.url
        return 'https://images.unsplash.com/photo-1618773928121-c32242e63f39?w=800'


# =============================================================================
# ROOM
# =============================================================================

class Room(models.Model):
    """
    Individual hotel room with comprehensive attributes.
    Core model of the booking system.
    """
    STATUS_CHOICES = [
        ('available', 'Available'),
        ('occupied', 'Occupied'),
        ('maintenance', 'Under Maintenance'),
        ('reserved', 'Reserved'),
    ]
    BED_TYPE_CHOICES = [
        ('single', 'Single Bed'),
        ('double', 'Double Bed'),
        ('queen', 'Queen Bed'),
        ('king', 'King Bed'),
        ('twin', 'Twin Beds'),
    ]

    room_number = models.CharField(max_length=10, unique=True)
    name = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    category = models.ForeignKey(RoomCategory, on_delete=models.CASCADE, related_name='rooms')
    description = models.TextField(blank=True, default='')
    short_description = models.CharField(max_length=300, blank=True, default='')
    price = models.DecimalField(max_digits=10, decimal_places=2)
    discount_price = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True)
    capacity_adults = models.IntegerField(default=2, validators=[MinValueValidator(1)])
    capacity_children = models.IntegerField(default=1, validators=[MinValueValidator(0)])
    floor = models.IntegerField(default=1)
    size = models.IntegerField(default=300, help_text='Room size in sq ft')
    bed_type = models.CharField(max_length=10, choices=BED_TYPE_CHOICES, default='double')
    bathroom = models.IntegerField(default=1)
    
    # Amenities
    ac = models.BooleanField(default=True, verbose_name='Air Conditioning')
    tv = models.BooleanField(default=True, verbose_name='Television')
    wifi = models.BooleanField(default=True, verbose_name='WiFi')
    mini_bar = models.BooleanField(default=False)
    balcony = models.BooleanField(default=False)
    sea_view = models.BooleanField(default=False)
    room_service = models.BooleanField(default=True)
    laundry = models.BooleanField(default=False)
    safe_box = models.BooleanField(default=True)
    coffee_maker = models.BooleanField(default=False)
    jacuzzi = models.BooleanField(default=False)
    swimming_pool_access = models.BooleanField(default=True)
    gym_access = models.BooleanField(default=True)
    spa_access = models.BooleanField(default=False)
    breakfast_included = models.BooleanField(default=False)
    parking = models.BooleanField(default=True)
    
    # Status & Meta
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='available')
    is_active = models.BooleanField(default=True)
    featured = models.BooleanField(default=False)
    rating = models.DecimalField(max_digits=3, decimal_places=1, default=4.5,
                                  validators=[MinValueValidator(0), MaxValueValidator(5)])
    total_reviews = models.IntegerField(default=0)
    main_image = models.ImageField(upload_to='rooms/', blank=True, null=True)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Room'
        verbose_name_plural = 'Rooms'
        ordering = ['room_number']

    def __str__(self):
        return f"{self.room_number} - {self.name}"

    @property
    def effective_price(self):
        """Return the discount price if available, otherwise the regular price."""
        return self.discount_price if self.discount_price else self.price

    @property
    def discount_percentage(self):
        """Calculate the discount percentage."""
        if self.discount_price and self.price > 0:
            return int(((self.price - self.discount_price) / self.price) * 100)
        return 0

    @property
    def main_image_url(self):
        if self.main_image:
            return self.main_image.url
        return 'https://images.unsplash.com/photo-1631049307264-da0ec9d70304?w=800'

    @property
    def is_available(self):
        return self.status == 'available' and self.is_active

    @property
    def amenities_list(self):
        """Return a list of available amenities."""
        amenities = []
        amenity_map = {
            'ac': ('bi-snow', 'Air Conditioning'),
            'tv': ('bi-tv', 'Television'),
            'wifi': ('bi-wifi', 'Free WiFi'),
            'mini_bar': ('bi-cup-straw', 'Mini Bar'),
            'balcony': ('bi-door-open', 'Balcony'),
            'sea_view': ('bi-water', 'Sea View'),
            'room_service': ('bi-bell', 'Room Service'),
            'laundry': ('bi-basket', 'Laundry'),
            'safe_box': ('bi-safe', 'Safe Box'),
            'coffee_maker': ('bi-cup-hot', 'Coffee Maker'),
            'jacuzzi': ('bi-droplet-half', 'Jacuzzi'),
            'swimming_pool_access': ('bi-life-preserver', 'Pool Access'),
            'gym_access': ('bi-bicycle', 'Gym Access'),
            'spa_access': ('bi-flower1', 'Spa Access'),
            'breakfast_included': ('bi-egg-fried', 'Breakfast'),
            'parking': ('bi-p-circle', 'Parking'),
        }
        for field, (icon, label) in amenity_map.items():
            if getattr(self, field, False):
                amenities.append({'icon': icon, 'label': label})
        return amenities

    def update_rating(self):
        """Recalculate rating from reviews."""
        reviews = self.reviews.all()
        if reviews.exists():
            self.rating = reviews.aggregate(models.Avg('rating'))['rating__avg'] or 0
            self.total_reviews = reviews.count()
            self.save(update_fields=['rating', 'total_reviews'])


# =============================================================================
# ROOM IMAGES
# =============================================================================

class RoomImage(models.Model):
    """Additional images for a room's photo gallery."""
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField(upload_to='rooms/gallery/')
    caption = models.CharField(max_length=200, blank=True, default='')
    is_primary = models.BooleanField(default=False)
    order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Room Image'
        verbose_name_plural = 'Room Images'
        ordering = ['order']

    def __str__(self):
        return f"Image for {self.room.name} - {self.caption or 'No Caption'}"


# =============================================================================
# BOOKING
# =============================================================================

class Booking(models.Model):
    """
    Room reservation record with pricing, status, and guest details.
    Central model linking customers to rooms.
    """
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('confirmed', 'Confirmed'),
        ('checked_in', 'Checked In'),
        ('checked_out', 'Checked Out'),
        ('cancelled', 'Cancelled'),
        ('refunded', 'Refunded'),
    ]

    booking_id = models.CharField(max_length=20, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='bookings')
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='bookings')
    check_in = models.DateField()
    check_out = models.DateField()
    adults = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    children = models.IntegerField(default=0, validators=[MinValueValidator(0)])
    special_request = models.TextField(blank=True, default='')
    
    # Pricing
    total_nights = models.IntegerField(default=1)
    room_price = models.DecimalField(max_digits=10, decimal_places=2)
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    grand_total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    
    # Coupon
    coupon_code = models.CharField(max_length=50, blank=True, default='')
    
    # Status
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')
    is_paid = models.BooleanField(default=False)
    
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Booking'
        verbose_name_plural = 'Bookings'
        ordering = ['-created_at']

    def __str__(self):
        return f"Booking {self.booking_id} - {self.room.name}"

    def save(self, *args, **kwargs):
        """Auto-generate booking ID and calculate pricing."""
        if not self.booking_id:
            self.booking_id = f"BK{timezone.now().strftime('%Y%m%d')}{uuid.uuid4().hex[:6].upper()}"
        if self.check_in and self.check_out:
            self.total_nights = max((self.check_out - self.check_in).days, 1)
        self.subtotal = self.room_price * self.total_nights
        if self.tax_amount == 0:
            settings = WebsiteSettings.load()
            self.tax_amount = (self.subtotal * settings.tax_percentage) / 100
        self.grand_total = self.subtotal + self.tax_amount - self.discount_amount
        super().save(*args, **kwargs)

    @property
    def status_badge(self):
        """Return Bootstrap badge class for status."""
        badges = {
            'pending': 'warning',
            'confirmed': 'primary',
            'checked_in': 'success',
            'checked_out': 'secondary',
            'cancelled': 'danger',
            'refunded': 'info',
        }
        return badges.get(self.status, 'secondary')

    @property
    def is_upcoming(self):
        return self.check_in > timezone.now().date() and self.status in ('pending', 'confirmed')

    @property
    def is_current(self):
        today = timezone.now().date()
        return self.check_in <= today <= self.check_out and self.status == 'checked_in'

    @property
    def is_past(self):
        return self.check_out < timezone.now().date() or self.status in ('checked_out', 'cancelled', 'refunded')


# =============================================================================
# PAYMENT
# =============================================================================

class Payment(models.Model):
    """Payment records linked to bookings."""
    METHOD_CHOICES = [
        ('cash', 'Cash'),
        ('upi', 'UPI'),
        ('debit_card', 'Debit Card'),
        ('credit_card', 'Credit Card'),
        ('net_banking', 'Net Banking'),
    ]
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('completed', 'Completed'),
        ('failed', 'Failed'),
        ('refunded', 'Refunded'),
    ]

    payment_id = models.CharField(max_length=20, unique=True, editable=False)
    booking = models.ForeignKey(Booking, on_delete=models.CASCADE, related_name='payments')
    amount = models.DecimalField(max_digits=10, decimal_places=2)
    method = models.CharField(max_length=15, choices=METHOD_CHOICES, default='cash')
    transaction_id = models.CharField(max_length=100, blank=True, default='')
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default='pending')
    notes = models.TextField(blank=True, default='')
    paid_at = models.DateTimeField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Payment'
        verbose_name_plural = 'Payments'
        ordering = ['-created_at']

    def __str__(self):
        return f"Payment {self.payment_id} - ₹{self.amount}"

    def save(self, *args, **kwargs):
        if not self.payment_id:
            self.payment_id = f"PAY{timezone.now().strftime('%Y%m%d')}{uuid.uuid4().hex[:6].upper()}"
        if self.status == 'completed' and not self.paid_at:
            self.paid_at = timezone.now()
        super().save(*args, **kwargs)


# =============================================================================
# INVOICE
# =============================================================================

class Invoice(models.Model):
    """Invoice records with PDF generation support."""
    invoice_number = models.CharField(max_length=20, unique=True, editable=False)
    booking = models.OneToOneField(Booking, on_delete=models.CASCADE, related_name='invoice')
    subtotal = models.DecimalField(max_digits=10, decimal_places=2)
    tax_amount = models.DecimalField(max_digits=10, decimal_places=2)
    discount_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    total = models.DecimalField(max_digits=10, decimal_places=2)
    notes = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Invoice'
        verbose_name_plural = 'Invoices'
        ordering = ['-created_at']

    def __str__(self):
        return f"Invoice {self.invoice_number}"

    def save(self, *args, **kwargs):
        if not self.invoice_number:
            self.invoice_number = f"INV{timezone.now().strftime('%Y%m%d')}{uuid.uuid4().hex[:6].upper()}"
        super().save(*args, **kwargs)


# =============================================================================
# REVIEW
# =============================================================================

class Review(models.Model):
    """Customer reviews and ratings for rooms."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='reviews')
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='reviews')
    booking = models.ForeignKey(Booking, on_delete=models.SET_NULL, null=True, blank=True, related_name='reviews')
    rating = models.IntegerField(validators=[MinValueValidator(1), MaxValueValidator(5)])
    title = models.CharField(max_length=200, blank=True, default='')
    comment = models.TextField()
    reply = models.TextField(blank=True, default='')
    is_approved = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Review'
        verbose_name_plural = 'Reviews'
        ordering = ['-created_at']
        unique_together = ['user', 'room', 'booking']

    def __str__(self):
        return f"{self.user.username} - {self.room.name} ({self.rating}★)"


# =============================================================================
# STAFF
# =============================================================================

class Staff(models.Model):
    """Hotel staff members with department and role information."""
    DEPARTMENT_CHOICES = [
        ('management', 'Management'),
        ('front_desk', 'Front Desk'),
        ('housekeeping', 'Housekeeping'),
        ('kitchen', 'Kitchen'),
        ('security', 'Security'),
        ('maintenance', 'Maintenance'),
        ('spa', 'Spa & Wellness'),
        ('restaurant', 'Restaurant'),
    ]
    SHIFT_CHOICES = [
        ('morning', 'Morning (6AM - 2PM)'),
        ('afternoon', 'Afternoon (2PM - 10PM)'),
        ('night', 'Night (10PM - 6AM)'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='staff_profile')
    employee_id = models.CharField(max_length=20, unique=True)
    department = models.CharField(max_length=20, choices=DEPARTMENT_CHOICES)
    position = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, blank=True, default='')
    salary = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    shift = models.CharField(max_length=10, choices=SHIFT_CHOICES, default='morning')
    image = models.ImageField(upload_to='staff/', blank=True, null=True)
    date_joined = models.DateField(default=timezone.now)
    is_active = models.BooleanField(default=True)
    bio = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Staff Member'
        verbose_name_plural = 'Staff Members'
        ordering = ['department', 'position']

    def __str__(self):
        return f"{self.user.get_full_name()} - {self.position}"


# =============================================================================
# GALLERY
# =============================================================================

class Gallery(models.Model):
    """Photo gallery for the hotel website."""
    CATEGORY_CHOICES = [
        ('rooms', 'Rooms'),
        ('restaurant', 'Restaurant'),
        ('pool', 'Swimming Pool'),
        ('spa', 'Spa'),
        ('gym', 'Gym'),
        ('lobby', 'Lobby'),
        ('garden', 'Garden'),
        ('events', 'Events'),
        ('exterior', 'Exterior'),
        ('other', 'Other'),
    ]

    title = models.CharField(max_length=200)
    image = models.ImageField(upload_to='gallery/')
    image_url = models.URLField(blank=True, default='')
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='other')
    description = models.TextField(blank=True, default='')
    featured = models.BooleanField(default=False)
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Gallery Image'
        verbose_name_plural = 'Gallery Images'
        ordering = ['order', '-created_at']

    def __str__(self):
        return self.title

    @property
    def display_image_url(self):
        if self.image:
            return self.image.url
        return self.image_url or 'https://images.unsplash.com/photo-1566073771259-6a8506099945?w=800'


# =============================================================================
# RESTAURANT MENU
# =============================================================================

class RestaurantMenu(models.Model):
    """Restaurant menu items with categories and pricing."""
    CATEGORY_CHOICES = [
        ('starters', 'Starters'),
        ('main_course', 'Main Course'),
        ('desserts', 'Desserts'),
        ('beverages', 'Beverages'),
        ('breakfast', 'Breakfast'),
        ('lunch', 'Lunch Special'),
        ('dinner', 'Dinner Special'),
        ('snacks', 'Snacks'),
    ]

    name = models.CharField(max_length=200)
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES)
    description = models.TextField(blank=True, default='')
    price = models.DecimalField(max_digits=8, decimal_places=2)
    image = models.ImageField(upload_to='restaurant/', blank=True, null=True)
    image_url = models.URLField(blank=True, default='')
    vegetarian = models.BooleanField(default=False)
    spicy_level = models.IntegerField(default=1, validators=[MinValueValidator(0), MaxValueValidator(5)])
    is_available = models.BooleanField(default=True)
    is_popular = models.BooleanField(default=False)
    preparation_time = models.IntegerField(default=20, help_text='Time in minutes')
    order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Menu Item'
        verbose_name_plural = 'Menu Items'
        ordering = ['category', 'order', 'name']

    def __str__(self):
        return f"{self.name} - ₹{self.price}"

    @property
    def display_image_url(self):
        if self.image:
            return self.image.url
        return self.image_url or 'https://images.unsplash.com/photo-1546069901-ba9599a7e63c?w=400'


# =============================================================================
# RESTAURANT ORDER
# =============================================================================

class RestaurantOrder(models.Model):
    """Customer restaurant orders with optional room delivery."""
    STATUS_CHOICES = [
        ('pending', 'Pending'),
        ('preparing', 'Preparing'),
        ('ready', 'Ready'),
        ('delivered', 'Delivered'),
        ('cancelled', 'Cancelled'),
    ]

    order_id = models.CharField(max_length=20, unique=True, editable=False)
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='restaurant_orders')
    room = models.ForeignKey(Room, on_delete=models.SET_NULL, null=True, blank=True, related_name='food_orders')
    items = models.ManyToManyField(RestaurantMenu, through='OrderItem')
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    status = models.CharField(max_length=15, choices=STATUS_CHOICES, default='pending')
    room_delivery = models.BooleanField(default=False)
    special_instructions = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = 'Restaurant Order'
        verbose_name_plural = 'Restaurant Orders'
        ordering = ['-created_at']

    def __str__(self):
        return f"Order {self.order_id}"

    def save(self, *args, **kwargs):
        if not self.order_id:
            self.order_id = f"FO{timezone.now().strftime('%Y%m%d')}{uuid.uuid4().hex[:6].upper()}"
        super().save(*args, **kwargs)


class OrderItem(models.Model):
    """Individual items in a restaurant order."""
    order = models.ForeignKey(RestaurantOrder, on_delete=models.CASCADE, related_name='order_items')
    menu_item = models.ForeignKey(RestaurantMenu, on_delete=models.CASCADE)
    quantity = models.IntegerField(default=1, validators=[MinValueValidator(1)])
    price = models.DecimalField(max_digits=8, decimal_places=2)

    class Meta:
        verbose_name = 'Order Item'
        verbose_name_plural = 'Order Items'

    def __str__(self):
        return f"{self.quantity}x {self.menu_item.name}"

    @property
    def total_price(self):
        return self.quantity * self.price


# =============================================================================
# OFFER / COUPON
# =============================================================================

class Offer(models.Model):
    """Promotional offers and discount coupons."""
    DISCOUNT_TYPE_CHOICES = [
        ('percentage', 'Percentage'),
        ('fixed', 'Fixed Amount'),
    ]

    title = models.CharField(max_length=200)
    code = models.CharField(max_length=50, unique=True)
    description = models.TextField(blank=True, default='')
    discount_type = models.CharField(max_length=10, choices=DISCOUNT_TYPE_CHOICES, default='percentage')
    discount_value = models.DecimalField(max_digits=10, decimal_places=2)
    min_booking_amount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    max_discount = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    valid_from = models.DateTimeField()
    valid_until = models.DateTimeField()
    usage_limit = models.IntegerField(default=100)
    used_count = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    image = models.ImageField(upload_to='offers/', blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Offer'
        verbose_name_plural = 'Offers'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} ({self.code})"

    @property
    def is_valid(self):
        now = timezone.now()
        return (
            self.is_active and
            self.valid_from <= now <= self.valid_until and
            self.used_count < self.usage_limit
        )

    def calculate_discount(self, amount):
        """Calculate the discount amount for a given booking amount."""
        if amount < self.min_booking_amount:
            return 0
        if self.discount_type == 'percentage':
            discount = (amount * self.discount_value) / 100
            if self.max_discount > 0:
                discount = min(discount, self.max_discount)
        else:
            discount = self.discount_value
        return min(discount, amount)


# =============================================================================
# NOTIFICATION
# =============================================================================

class Notification(models.Model):
    """User notifications for bookings, offers, and system events."""
    TYPE_CHOICES = [
        ('booking', 'Booking'),
        ('payment', 'Payment'),
        ('offer', 'Offer'),
        ('review', 'Review'),
        ('system', 'System'),
        ('reminder', 'Reminder'),
    ]

    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications')
    title = models.CharField(max_length=200)
    message = models.TextField()
    notification_type = models.CharField(max_length=10, choices=TYPE_CHOICES, default='system')
    icon = models.CharField(max_length=50, default='bi-bell')
    link = models.CharField(max_length=500, blank=True, default='')
    is_read = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.title} → {self.user.username}"


# =============================================================================
# CONTACT MESSAGE
# =============================================================================

class ContactMessage(models.Model):
    """Messages submitted through the contact form."""
    name = models.CharField(max_length=200)
    email = models.EmailField()
    phone = models.CharField(max_length=20, blank=True, default='')
    subject = models.CharField(max_length=300)
    message = models.TextField()
    is_read = models.BooleanField(default=False)
    replied = models.BooleanField(default=False)
    reply_message = models.TextField(blank=True, default='')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Contact Message'
        verbose_name_plural = 'Contact Messages'
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.name} - {self.subject}"


# =============================================================================
# FAQ
# =============================================================================

class FAQ(models.Model):
    """Frequently Asked Questions for the hotel website."""
    CATEGORY_CHOICES = [
        ('general', 'General'),
        ('booking', 'Booking'),
        ('rooms', 'Rooms'),
        ('payment', 'Payment'),
        ('facilities', 'Facilities'),
        ('policies', 'Policies'),
    ]

    question = models.CharField(max_length=500)
    answer = models.TextField()
    category = models.CharField(max_length=20, choices=CATEGORY_CHOICES, default='general')
    order = models.IntegerField(default=0)
    is_active = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'FAQ'
        verbose_name_plural = 'FAQs'
        ordering = ['order', 'category']

    def __str__(self):
        return self.question


# =============================================================================
# TESTIMONIAL
# =============================================================================

class Testimonial(models.Model):
    """Customer testimonials displayed on the homepage."""
    name = models.CharField(max_length=200)
    designation = models.CharField(max_length=200, blank=True, default='')
    company = models.CharField(max_length=200, blank=True, default='')
    message = models.TextField()
    rating = models.IntegerField(default=5, validators=[MinValueValidator(1), MaxValueValidator(5)])
    image = models.ImageField(upload_to='testimonials/', blank=True, null=True)
    image_url = models.URLField(blank=True, default='')
    is_active = models.BooleanField(default=True)
    order = models.IntegerField(default=0)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Testimonial'
        verbose_name_plural = 'Testimonials'
        ordering = ['order', '-created_at']

    def __str__(self):
        return f"{self.name} - {self.rating}★"

    @property
    def display_image_url(self):
        if self.image:
            return self.image.url
        return self.image_url or f'https://ui-avatars.com/api/?name={self.name}&background=1a3a6b&color=fff&size=200'


# =============================================================================
# WISHLIST
# =============================================================================

class Wishlist(models.Model):
    """Customer's saved/favorited rooms."""
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='wishlist')
    room = models.ForeignKey(Room, on_delete=models.CASCADE, related_name='wishlisted_by')
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Wishlist Item'
        verbose_name_plural = 'Wishlist Items'
        unique_together = ['user', 'room']
        ordering = ['-created_at']

    def __str__(self):
        return f"{self.user.username} ♥ {self.room.name}"


# =============================================================================
# HOTEL EVENT
# =============================================================================

class HotelEvent(models.Model):
    """Special hotel events and packages."""
    title = models.CharField(max_length=200)
    slug = models.SlugField(unique=True)
    description = models.TextField()
    short_description = models.CharField(max_length=300, blank=True, default='')
    event_date = models.DateTimeField()
    end_date = models.DateTimeField(blank=True, null=True)
    venue = models.CharField(max_length=200, blank=True, default='')
    price = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    capacity = models.IntegerField(default=100)
    image = models.ImageField(upload_to='events/', blank=True, null=True)
    image_url = models.URLField(blank=True, default='')
    is_active = models.BooleanField(default=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = 'Hotel Event'
        verbose_name_plural = 'Hotel Events'
        ordering = ['event_date']

    def __str__(self):
        return self.title

    @property
    def is_upcoming(self):
        return self.event_date > timezone.now()

    @property
    def display_image_url(self):
        if self.image:
            return self.image.url
        return self.image_url or 'https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=800'
