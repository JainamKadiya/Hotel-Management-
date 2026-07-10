"""
Hotel Management System — Views
=================================
Complete view layer with public pages, authentication, customer dashboard,
admin dashboard, API endpoints, and AJAX handlers.
"""

import json
from datetime import datetime, date
from decimal import Decimal
from django.shortcuts import render, redirect, get_object_or_404
from django.http import JsonResponse, HttpResponse
from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib.auth.models import User
from django.views.decorators.http import require_POST, require_GET
from django.views.decorators.csrf import csrf_exempt
from django.core.paginator import Paginator
from django.db.models import Q, Sum, Count, Avg, F
from django.utils import timezone
from django.template.loader import render_to_string

from .models import (
    WebsiteSettings, CustomerProfile, RoomCategory, Room, RoomImage,
    Booking, Payment, Invoice, Review, Staff, Gallery, RestaurantMenu,
    RestaurantOrder, OrderItem, Offer, Notification, ContactMessage,
    FAQ, Testimonial, Wishlist, HotelEvent
)
from .forms import (
    LoginForm, RegisterForm, BookingForm, UserProfileForm, CustomerProfileForm,
    ReviewForm, ContactForm, RoomForm, RoomCategoryForm, StaffForm,
    GalleryForm, MenuItemForm, OfferForm, FAQForm, WebsiteSettingsForm,
    PaymentForm, SearchForm
)
from .utils import calculate_booking_price, send_notification, generate_invoice_pdf, chatbot_response


# =============================================================================
# PUBLIC PAGES
# =============================================================================

def home(request):
    """Landing page with hero slider, featured rooms, testimonials, etc."""
    featured_rooms = Room.objects.filter(featured=True, is_active=True)[:6]
    categories = RoomCategory.objects.filter(is_active=True)
    testimonials = Testimonial.objects.filter(is_active=True)[:6]
    gallery_images = Gallery.objects.filter(is_active=True, featured=True)[:8]
    faqs = FAQ.objects.filter(is_active=True)[:8]
    popular_rooms = Room.objects.filter(is_active=True).order_by('-rating')[:6]
    events = HotelEvent.objects.filter(is_active=True, event_date__gte=timezone.now())[:4]
    offers = Offer.objects.filter(is_active=True, valid_until__gte=timezone.now())[:3]
    
    # Statistics
    total_rooms = Room.objects.filter(is_active=True).count()
    total_bookings = Booking.objects.filter(status__in=['confirmed', 'checked_in', 'checked_out']).count()
    happy_guests = total_bookings
    total_staff = Staff.objects.filter(is_active=True).count()
    
    context = {
        'featured_rooms': featured_rooms,
        'categories': categories,
        'testimonials': testimonials,
        'gallery_images': gallery_images,
        'faqs': faqs,
        'popular_rooms': popular_rooms,
        'events': events,
        'offers': offers,
        'total_rooms': total_rooms,
        'total_bookings': total_bookings,
        'happy_guests': happy_guests,
        'total_staff': total_staff,
        'search_form': SearchForm(),
    }
    return render(request, 'home.html', context)


def rooms_list(request):
    """Room listing with search, filter, and AJAX pagination."""
    rooms = Room.objects.filter(is_active=True).select_related('category')
    categories = RoomCategory.objects.filter(is_active=True)
    
    # Search & Filter
    category_slug = request.GET.get('category', '')
    min_price = request.GET.get('min_price', '')
    max_price = request.GET.get('max_price', '')
    guests = request.GET.get('guests', '')
    bed_type = request.GET.get('bed_type', '')
    rating = request.GET.get('rating', '')
    sort_by = request.GET.get('sort', 'name')
    search = request.GET.get('search', '')
    
    # Boolean amenity filters
    amenity_filters = {
        'ac': request.GET.get('ac', ''),
        'wifi': request.GET.get('wifi', ''),
        'swimming_pool_access': request.GET.get('pool', ''),
        'breakfast_included': request.GET.get('breakfast', ''),
        'parking': request.GET.get('parking', ''),
        'spa_access': request.GET.get('spa', ''),
        'balcony': request.GET.get('balcony', ''),
    }
    
    if search:
        rooms = rooms.filter(Q(name__icontains=search) | Q(description__icontains=search))
    if category_slug:
        rooms = rooms.filter(category__slug=category_slug)
    if min_price:
        rooms = rooms.filter(price__gte=Decimal(min_price))
    if max_price:
        rooms = rooms.filter(price__lte=Decimal(max_price))
    if guests:
        rooms = rooms.filter(capacity_adults__gte=int(guests))
    if bed_type:
        rooms = rooms.filter(bed_type=bed_type)
    if rating:
        rooms = rooms.filter(rating__gte=Decimal(rating))
    
    for field, value in amenity_filters.items():
        if value == 'true':
            rooms = rooms.filter(**{field: True})
    
    # Sorting
    sort_options = {
        'name': 'name',
        'price_low': 'price',
        'price_high': '-price',
        'rating': '-rating',
        'newest': '-created_at',
    }
    rooms = rooms.order_by(sort_options.get(sort_by, 'name'))
    
    # Pagination (12 per page)
    paginator = Paginator(rooms, 12)
    page = request.GET.get('page', 1)
    rooms_page = paginator.get_page(page)
    
    # AJAX response
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        html = render_to_string('includes/room_cards.html', {'rooms': rooms_page}, request=request)
        pagination_html = render_to_string('includes/pagination.html', {'page_obj': rooms_page}, request=request)
        return JsonResponse({
            'success': True,
            'html': html,
            'pagination': pagination_html,
            'total': paginator.count,
        })
    
    context = {
        'rooms': rooms_page,
        'categories': categories,
        'current_category': category_slug,
        'current_sort': sort_by,
    }
    return render(request, 'rooms.html', context)


def room_detail(request, slug):
    """Room detail page with gallery, amenities, reviews, and booking form."""
    room = get_object_or_404(Room, slug=slug, is_active=True)
    images = room.images.all()
    reviews = room.reviews.filter(is_approved=True).order_by('-created_at')
    similar_rooms = Room.objects.filter(
        category=room.category, is_active=True
    ).exclude(pk=room.pk)[:4]
    
    # Check if user has this room in wishlist
    in_wishlist = False
    user_has_reviewed = False
    if request.user.is_authenticated:
        in_wishlist = Wishlist.objects.filter(user=request.user, room=room).exists()
        user_has_reviewed = Review.objects.filter(user=request.user, room=room).exists()
    
    # Paginate reviews
    paginator = Paginator(reviews, 5)
    page = request.GET.get('page', 1)
    reviews_page = paginator.get_page(page)
    
    context = {
        'room': room,
        'images': images,
        'reviews': reviews_page,
        'similar_rooms': similar_rooms,
        'booking_form': BookingForm(),
        'review_form': ReviewForm(),
        'in_wishlist': in_wishlist,
        'user_has_reviewed': user_has_reviewed,
        'rating_distribution': _get_rating_distribution(room),
    }
    return render(request, 'room_detail.html', context)


def _get_rating_distribution(room):
    """Calculate star rating distribution for a room."""
    total = room.reviews.filter(is_approved=True).count()
    if total == 0:
        return {i: 0 for i in range(1, 6)}
    distribution = {}
    for i in range(1, 6):
        count = room.reviews.filter(rating=i, is_approved=True).count()
        distribution[i] = int((count / total) * 100)
    return distribution


def restaurant_view(request):
    """Restaurant page with categorized menu."""
    menu_items = RestaurantMenu.objects.filter(is_available=True)
    categories = RestaurantMenu.CATEGORY_CHOICES
    popular_items = menu_items.filter(is_popular=True)[:6]
    
    context = {
        'menu_items': menu_items,
        'categories': categories,
        'popular_items': popular_items,
    }
    return render(request, 'restaurant.html', context)


def gallery_view(request):
    """Photo gallery with category filter."""
    images = Gallery.objects.filter(is_active=True)
    category = request.GET.get('category', '')
    if category:
        images = images.filter(category=category)
    
    paginator = Paginator(images, 12)
    page = request.GET.get('page', 1)
    images_page = paginator.get_page(page)
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        html = render_to_string('includes/gallery_grid.html', {'images': images_page}, request=request)
        return JsonResponse({'success': True, 'html': html})
    
    context = {
        'images': images_page,
        'categories': Gallery.CATEGORY_CHOICES,
        'current_category': category,
    }
    return render(request, 'gallery.html', context)


def about_view(request):
    """About the hotel page."""
    staff = Staff.objects.filter(is_active=True, department='management')[:4]
    return render(request, 'about.html', {'staff': staff})


def contact_view(request):
    """Contact page with AJAX form submission."""
    if request.method == 'POST' and request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        form = ContactForm(request.POST)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True, 'message': 'Thank you! Your message has been sent successfully.'})
        return JsonResponse({'success': False, 'errors': form.errors})
    
    return render(request, 'contact.html', {'form': ContactForm()})


# =============================================================================
# AUTHENTICATION (AJAX)
# =============================================================================

def login_view(request):
    """AJAX login handler."""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
        username = request.POST.get('username', '')
        password = request.POST.get('password', '')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            # Create profile if it doesn't exist
            CustomerProfile.objects.get_or_create(user=user)
            
            redirect_url = request.POST.get('next', '/')
            if user.is_staff or user.is_superuser:
                redirect_url = '/admin-dashboard/'
            elif redirect_url in ('', '/login/'):
                redirect_url = '/dashboard/'
            
            if is_ajax:
                return JsonResponse({
                    'success': True,
                    'message': f'Welcome back, {user.get_full_name() or user.username}!',
                    'redirect': redirect_url,
                })
            return redirect(redirect_url)
        else:
            if is_ajax:
                return JsonResponse({'success': False, 'message': 'Invalid username or password.'})
    
    return render(request, 'login.html', {'form': LoginForm()})


def register_view(request):
    """AJAX registration handler."""
    if request.user.is_authenticated:
        return redirect('home')
    
    if request.method == 'POST':
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
        form = RegisterForm(request.POST)
        
        if form.is_valid():
            user = form.save()
            # Create customer profile
            phone = request.POST.get('phone', '')
            CustomerProfile.objects.create(user=user, phone=phone)
            
            # Send welcome notification
            send_notification(
                user, 'Welcome to The Royal Grand Hotel! 🏨',
                'Thank you for joining us. Explore our luxury rooms and book your dream stay.',
                'system', 'bi-stars', '/rooms/'
            )
            
            login(request, user)
            
            if is_ajax:
                return JsonResponse({
                    'success': True,
                    'message': 'Account created successfully! Welcome aboard!',
                    'redirect': '/dashboard/',
                })
            return redirect('/dashboard/')
        else:
            if is_ajax:
                errors = {field: str(error[0]) for field, error in form.errors.items()}
                return JsonResponse({'success': False, 'errors': errors, 'message': 'Please fix the errors below.'})
    else:
        form = RegisterForm()
    
    return render(request, 'register.html', {'form': form})


def logout_view(request):
    """Logout user and redirect to home."""
    logout(request)
    return redirect('/')


# =============================================================================
# CUSTOMER DASHBOARD
# =============================================================================

@login_required
def customer_dashboard(request):
    """Customer dashboard overview."""
    profile, _ = CustomerProfile.objects.get_or_create(user=request.user)
    bookings = Booking.objects.filter(user=request.user)
    
    upcoming_bookings = bookings.filter(
        check_in__gt=timezone.now().date(),
        status__in=['pending', 'confirmed']
    )[:5]
    current_booking = bookings.filter(
        check_in__lte=timezone.now().date(),
        check_out__gte=timezone.now().date(),
        status='checked_in'
    ).first()
    recent_bookings = bookings.order_by('-created_at')[:5]
    
    total_spent = bookings.filter(
        is_paid=True, status__in=['confirmed', 'checked_in', 'checked_out']
    ).aggregate(total=Sum('grand_total'))['total'] or 0
    
    notifications = Notification.objects.filter(user=request.user, is_read=False)[:5]
    wishlist_count = Wishlist.objects.filter(user=request.user).count()
    
    context = {
        'profile': profile,
        'upcoming_bookings': upcoming_bookings,
        'current_booking': current_booking,
        'recent_bookings': recent_bookings,
        'total_bookings': bookings.count(),
        'total_spent': total_spent,
        'notifications': notifications,
        'wishlist_count': wishlist_count,
    }
    return render(request, 'customer/dashboard.html', context)


@login_required
def customer_bookings(request):
    """Customer booking history with filters."""
    bookings = Booking.objects.filter(user=request.user).order_by('-created_at')
    
    status_filter = request.GET.get('status', '')
    if status_filter:
        bookings = bookings.filter(status=status_filter)
    
    paginator = Paginator(bookings, 10)
    page = request.GET.get('page', 1)
    bookings_page = paginator.get_page(page)
    
    context = {
        'bookings': bookings_page,
        'current_status': status_filter,
    }
    return render(request, 'customer/bookings.html', context)


@login_required
def customer_booking_detail(request, booking_id):
    """Single booking detail view."""
    booking = get_object_or_404(Booking, booking_id=booking_id, user=request.user)
    payments = booking.payments.all()
    
    context = {
        'booking': booking,
        'payments': payments,
    }
    return render(request, 'customer/booking_detail.html', context)


@login_required
def customer_profile(request):
    """Edit customer profile with AJAX support."""
    profile, _ = CustomerProfile.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
        user_form = UserProfileForm(request.POST, instance=request.user)
        profile_form = CustomerProfileForm(request.POST, request.FILES, instance=profile)
        
        if user_form.is_valid() and profile_form.is_valid():
            user_form.save()
            profile_form.save()
            
            if is_ajax:
                return JsonResponse({'success': True, 'message': 'Profile updated successfully!'})
            return redirect('customer_profile')
        else:
            if is_ajax:
                errors = {**user_form.errors, **profile_form.errors}
                return JsonResponse({'success': False, 'errors': errors})
    else:
        user_form = UserProfileForm(instance=request.user)
        profile_form = CustomerProfileForm(instance=profile)
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'profile': profile,
    }
    return render(request, 'customer/profile.html', context)


@login_required
def customer_wishlist(request):
    """Customer's saved rooms."""
    wishlist = Wishlist.objects.filter(user=request.user).select_related('room', 'room__category')
    return render(request, 'customer/wishlist.html', {'wishlist': wishlist})


@login_required
def customer_reviews(request):
    """Customer's submitted reviews."""
    reviews = Review.objects.filter(user=request.user).select_related('room')
    return render(request, 'customer/reviews.html', {'reviews': reviews})


@login_required
def customer_notifications(request):
    """Customer notification feed."""
    notifications = Notification.objects.filter(user=request.user).order_by('-created_at')
    
    # Mark all as read
    if request.GET.get('mark_read') == 'all':
        notifications.update(is_read=True)
        return JsonResponse({'success': True})
    
    paginator = Paginator(notifications, 20)
    page = request.GET.get('page', 1)
    notifications_page = paginator.get_page(page)
    
    return render(request, 'customer/notifications.html', {'notifications': notifications_page})


# =============================================================================
# BOOKING SYSTEM (AJAX)
# =============================================================================

@login_required
def book_room(request, slug):
    """Handle room booking with AJAX."""
    room = get_object_or_404(Room, slug=slug, is_active=True)
    
    if request.method == 'POST':
        is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
        form = BookingForm(request.POST)
        
        if form.is_valid():
            booking = form.save(commit=False)
            booking.user = request.user
            booking.room = room
            booking.room_price = room.effective_price
            
            # Apply coupon
            coupon = None
            coupon_code = form.cleaned_data.get('coupon_code', '')
            if coupon_code:
                try:
                    coupon = Offer.objects.get(code__iexact=coupon_code, is_active=True)
                    if coupon.is_valid:
                        booking.coupon_code = coupon_code
                    else:
                        coupon = None
                except Offer.DoesNotExist:
                    coupon = None
            
            # Calculate pricing
            price_data = calculate_booking_price(room, booking.check_in, booking.check_out, coupon)
            booking.total_nights = price_data['total_nights']
            booking.subtotal = Decimal(str(price_data['subtotal']))
            booking.tax_amount = Decimal(str(price_data['tax']))
            booking.discount_amount = Decimal(str(price_data['discount']))
            booking.grand_total = Decimal(str(price_data['grand_total']))
            booking.save()
            
            if coupon:
                coupon.used_count += 1
                coupon.save(update_fields=['used_count'])
            
            # Create payment record
            Payment.objects.create(
                booking=booking,
                amount=booking.grand_total,
                method=request.POST.get('payment_method', 'cash'),
                status='pending',
            )
            
            # Create invoice
            Invoice.objects.create(
                booking=booking,
                subtotal=booking.subtotal,
                tax_amount=booking.tax_amount,
                discount_amount=booking.discount_amount,
                total=booking.grand_total,
            )
            
            # Send notification
            send_notification(
                request.user,
                'Booking Confirmed! 🎉',
                f'Your booking for {room.name} from {booking.check_in} to {booking.check_out} has been confirmed.',
                'booking', 'bi-calendar-check', f'/dashboard/booking/{booking.booking_id}/'
            )
            
            if is_ajax:
                return JsonResponse({
                    'success': True,
                    'message': 'Room booked successfully!',
                    'booking_id': booking.booking_id,
                    'redirect': f'/dashboard/booking/{booking.booking_id}/',
                })
            return redirect(f'/dashboard/booking/{booking.booking_id}/')
        else:
            if is_ajax:
                return JsonResponse({'success': False, 'errors': form.errors})
    
    return redirect(f'/room/{slug}/')


@login_required
def cancel_booking(request, booking_id):
    """Cancel a booking with AJAX."""
    booking = get_object_or_404(Booking, booking_id=booking_id, user=request.user)
    
    if request.method == 'POST' and request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        if booking.status in ('pending', 'confirmed'):
            booking.status = 'cancelled'
            booking.save(update_fields=['status'])
            
            send_notification(
                request.user,
                'Booking Cancelled',
                f'Your booking {booking.booking_id} for {booking.room.name} has been cancelled.',
                'booking', 'bi-x-circle', '/dashboard/bookings/'
            )
            
            return JsonResponse({'success': True, 'message': 'Booking cancelled successfully.'})
        return JsonResponse({'success': False, 'message': 'This booking cannot be cancelled.'})
    
    return JsonResponse({'success': False, 'message': 'Invalid request.'})


@login_required
def download_invoice(request, booking_id):
    """Download invoice as text file."""
    booking = get_object_or_404(Booking, booking_id=booking_id, user=request.user)
    return generate_invoice_pdf(booking)


# =============================================================================
# API ENDPOINTS (AJAX / JSON)
# =============================================================================

def api_search_rooms(request):
    """AJAX room search endpoint."""
    rooms = Room.objects.filter(is_active=True, status='available')
    
    q = request.GET.get('q', '')
    category = request.GET.get('category', '')
    check_in = request.GET.get('check_in', '')
    check_out = request.GET.get('check_out', '')
    guests = request.GET.get('guests', '')
    
    if q:
        rooms = rooms.filter(Q(name__icontains=q) | Q(description__icontains=q) | Q(category__name__icontains=q))
    if category:
        rooms = rooms.filter(category__slug=category)
    if guests:
        rooms = rooms.filter(capacity_adults__gte=int(guests))
    
    if check_in and check_out:
        try:
            ci = datetime.strptime(check_in, '%Y-%m-%d').date()
            co = datetime.strptime(check_out, '%Y-%m-%d').date()
            booked_rooms = Booking.objects.filter(
                Q(check_in__lt=co) & Q(check_out__gt=ci),
                status__in=['confirmed', 'checked_in']
            ).values_list('room_id', flat=True)
            rooms = rooms.exclude(id__in=booked_rooms)
        except (ValueError, TypeError):
            pass
    
    results = []
    for room in rooms[:20]:
        results.append({
            'id': room.id,
            'name': room.name,
            'slug': room.slug,
            'category': room.category.name,
            'price': float(room.effective_price),
            'original_price': float(room.price),
            'rating': float(room.rating),
            'image': room.main_image_url,
            'capacity': room.capacity_adults,
            'bed_type': room.get_bed_type_display(),
        })
    
    return JsonResponse({'success': True, 'rooms': results, 'total': len(results)})


def api_check_availability(request):
    """Check room availability for given dates."""
    room_id = request.GET.get('room_id')
    check_in = request.GET.get('check_in')
    check_out = request.GET.get('check_out')
    
    if not all([room_id, check_in, check_out]):
        return JsonResponse({'success': False, 'message': 'Missing required fields.'})
    
    try:
        room = Room.objects.get(id=room_id, is_active=True)
        ci = datetime.strptime(check_in, '%Y-%m-%d').date()
        co = datetime.strptime(check_out, '%Y-%m-%d').date()
        
        conflicts = Booking.objects.filter(
            room=room,
            status__in=['confirmed', 'checked_in'],
            check_in__lt=co,
            check_out__gt=ci,
        ).exists()
        
        available = not conflicts and room.status == 'available'
        
        price_info = None
        if available:
            price_info = calculate_booking_price(room, ci, co)
        
        return JsonResponse({
            'success': True,
            'available': available,
            'price': price_info,
        })
    except (Room.DoesNotExist, ValueError):
        return JsonResponse({'success': False, 'message': 'Invalid room or dates.'})


def api_calculate_price(request):
    """Calculate booking price dynamically."""
    room_id = request.GET.get('room_id')
    check_in = request.GET.get('check_in')
    check_out = request.GET.get('check_out')
    coupon_code = request.GET.get('coupon', '')
    
    try:
        room = Room.objects.get(id=room_id)
        ci = datetime.strptime(check_in, '%Y-%m-%d').date()
        co = datetime.strptime(check_out, '%Y-%m-%d').date()
        
        coupon = None
        if coupon_code:
            try:
                coupon = Offer.objects.get(code__iexact=coupon_code, is_active=True)
                if not coupon.is_valid:
                    coupon = None
            except Offer.DoesNotExist:
                pass
        
        price_data = calculate_booking_price(room, ci, co, coupon)
        return JsonResponse({'success': True, **price_data})
    except (Room.DoesNotExist, ValueError, TypeError):
        return JsonResponse({'success': False, 'message': 'Could not calculate price.'})


@require_POST
def api_chatbot(request):
    """AI chatbot API endpoint."""
    try:
        body = json.loads(request.body) if request.content_type == 'application/json' else request.POST
        message = body.get('message', '')
    except json.JSONDecodeError:
        message = request.POST.get('message', '')
    
    if not message:
        return JsonResponse({'success': False, 'message': 'Please enter a message.'})
    
    response = chatbot_response(message)
    return JsonResponse({'success': True, **response})


@login_required
@require_POST
def api_toggle_wishlist(request):
    """Toggle room in wishlist."""
    try:
        body = json.loads(request.body) if request.content_type == 'application/json' else request.POST
        room_id = body.get('room_id')
    except json.JSONDecodeError:
        room_id = request.POST.get('room_id')
    
    try:
        room = Room.objects.get(id=room_id)
        wishlist, created = Wishlist.objects.get_or_create(user=request.user, room=room)
        if not created:
            wishlist.delete()
            return JsonResponse({'success': True, 'added': False, 'message': 'Removed from wishlist.'})
        return JsonResponse({'success': True, 'added': True, 'message': 'Added to wishlist!'})
    except Room.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Room not found.'})


def api_apply_coupon(request):
    """Validate and apply promo code."""
    code = request.GET.get('code', '')
    amount = request.GET.get('amount', '0')
    
    try:
        coupon = Offer.objects.get(code__iexact=code)
        if not coupon.is_valid:
            return JsonResponse({'success': False, 'message': 'This coupon has expired or reached its usage limit.'})
        
        discount = coupon.calculate_discount(Decimal(amount))
        return JsonResponse({
            'success': True,
            'discount': float(discount),
            'discount_type': coupon.discount_type,
            'discount_value': float(coupon.discount_value),
            'message': f'Coupon applied! You save ₹{discount:,.0f}',
        })
    except Offer.DoesNotExist:
        return JsonResponse({'success': False, 'message': 'Invalid coupon code.'})


@login_required
@require_POST
def submit_review(request, slug):
    """Submit a room review via AJAX."""
    room = get_object_or_404(Room, slug=slug)
    
    is_ajax = request.headers.get('X-Requested-With') == 'XMLHttpRequest'
    form = ReviewForm(request.POST)
    
    if form.is_valid():
        review = form.save(commit=False)
        review.user = request.user
        review.room = room
        review.save()
        room.update_rating()
        
        if is_ajax:
            return JsonResponse({
                'success': True,
                'message': 'Review submitted successfully!',
                'review': {
                    'user': request.user.get_full_name() or request.user.username,
                    'rating': review.rating,
                    'title': review.title,
                    'comment': review.comment,
                    'date': review.created_at.strftime('%B %d, %Y'),
                }
            })
        return redirect(f'/room/{slug}/')
    
    if is_ajax:
        return JsonResponse({'success': False, 'errors': form.errors})
    return redirect(f'/room/{slug}/')


@login_required
def mark_notification_read(request, pk):
    """Mark a single notification as read."""
    notification = get_object_or_404(Notification, pk=pk, user=request.user)
    notification.is_read = True
    notification.save(update_fields=['is_read'])
    
    if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        return JsonResponse({'success': True})
    return redirect(notification.link or '/dashboard/notifications/')


# =============================================================================
# ADMIN DASHBOARD
# =============================================================================

@login_required
def admin_dashboard(request):
    """Admin dashboard with stats, charts, and recent activity."""
    today = timezone.now().date()
    this_month_start = today.replace(day=1)
    
    total_rooms = Room.objects.count()
    total_bookings = Booking.objects.count()
    total_customers = User.objects.filter(is_staff=False, is_superuser=False).count()
    total_revenue = Payment.objects.filter(status='completed').aggregate(total=Sum('amount'))['total'] or 0
    
    # Monthly stats
    monthly_bookings = Booking.objects.filter(created_at__date__gte=this_month_start).count()
    monthly_revenue = Payment.objects.filter(
        status='completed', created_at__date__gte=this_month_start
    ).aggregate(total=Sum('amount'))['total'] or 0
    
    # Occupancy
    occupied_rooms = Room.objects.filter(status='occupied').count()
    available_rooms = Room.objects.filter(status='available').count()
    occupancy_rate = (occupied_rooms / total_rooms * 100) if total_rooms > 0 else 0
    
    # Recent bookings
    recent_bookings = Booking.objects.select_related('user', 'room').order_by('-created_at')[:10]
    
    # Latest customers
    latest_customers = User.objects.filter(
        is_staff=False, is_superuser=False
    ).order_by('-date_joined')[:5]
    
    # Unread messages
    unread_messages = ContactMessage.objects.filter(is_read=False).count()
    
    # Pending bookings
    pending_bookings = Booking.objects.filter(status='pending').count()
    
    # Revenue data for chart (last 6 months)
    revenue_data = []
    revenue_labels = []
    for i in range(5, -1, -1):
        month = today.month - i
        year = today.year
        if month <= 0:
            month += 12
            year -= 1
        month_revenue = Payment.objects.filter(
            status='completed',
            created_at__month=month,
            created_at__year=year
        ).aggregate(total=Sum('amount'))['total'] or 0
        revenue_data.append(float(month_revenue))
        revenue_labels.append(datetime(year, month, 1).strftime('%b %Y'))
    
    # Booking status distribution
    booking_status_data = {}
    for status, label in Booking.STATUS_CHOICES:
        booking_status_data[label] = Booking.objects.filter(status=status).count()
    
    context = {
        'total_rooms': total_rooms,
        'total_bookings': total_bookings,
        'total_customers': total_customers,
        'total_revenue': total_revenue,
        'monthly_bookings': monthly_bookings,
        'monthly_revenue': monthly_revenue,
        'occupancy_rate': round(occupancy_rate, 1),
        'occupied_rooms': occupied_rooms,
        'available_rooms': available_rooms,
        'recent_bookings': recent_bookings,
        'latest_customers': latest_customers,
        'unread_messages': unread_messages,
        'pending_bookings': pending_bookings,
        'revenue_data': json.dumps(revenue_data),
        'revenue_labels': json.dumps(revenue_labels),
        'booking_status_data': json.dumps(booking_status_data),
    }
    return render(request, 'admin/dashboard.html', context)


# ----- Admin CRUD Views -----

@login_required
def admin_rooms(request):
    """Admin room management."""
    rooms = Room.objects.select_related('category').all()
    categories = RoomCategory.objects.all()
    
    if request.method == 'POST':
        form = RoomForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': True, 'message': 'Room created successfully!'})
            return redirect('admin_rooms')
        else:
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': False, 'errors': form.errors})
    
    context = {'rooms': rooms, 'categories': categories, 'form': RoomForm()}
    return render(request, 'admin/rooms.html', context)


@login_required
def admin_room_edit(request, pk):
    """Edit a room."""
    room = get_object_or_404(Room, pk=pk)
    if request.method == 'POST':
        form = RoomForm(request.POST, request.FILES, instance=room)
        if form.is_valid():
            form.save()
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': True, 'message': 'Room updated!'})
            return redirect('admin_rooms')
    return JsonResponse({'success': False, 'message': 'Invalid request.'})


@login_required
def admin_room_delete(request, pk):
    """Delete a room."""
    if request.method == 'POST':
        room = get_object_or_404(Room, pk=pk)
        room.is_active = False
        room.save(update_fields=['is_active'])
        return JsonResponse({'success': True, 'message': 'Room deactivated.'})
    return JsonResponse({'success': False})


@login_required
def admin_categories(request):
    """Admin category management."""
    categories = RoomCategory.objects.all()
    
    if request.method == 'POST':
        form = RoomCategoryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': True, 'message': 'Category created!'})
            return redirect('admin_categories')
    
    context = {'categories': categories, 'form': RoomCategoryForm()}
    return render(request, 'admin/categories.html', context)


@login_required
def admin_bookings(request):
    """Admin booking management."""
    bookings = Booking.objects.select_related('user', 'room').order_by('-created_at')
    
    status = request.GET.get('status', '')
    if status:
        bookings = bookings.filter(status=status)
    
    paginator = Paginator(bookings, 20)
    page = request.GET.get('page', 1)
    bookings_page = paginator.get_page(page)
    
    context = {'bookings': bookings_page, 'current_status': status}
    return render(request, 'admin/bookings.html', context)


@login_required
def admin_booking_update(request, pk):
    """Update booking status."""
    if request.method == 'POST':
        booking = get_object_or_404(Booking, pk=pk)
        new_status = request.POST.get('status', '')
        if new_status in dict(Booking.STATUS_CHOICES):
            booking.status = new_status
            booking.save(update_fields=['status'])
            
            # If confirmed, mark payment as completed
            if new_status == 'confirmed':
                booking.is_paid = True
                booking.save(update_fields=['is_paid'])
                booking.payments.filter(status='pending').update(
                    status='completed', paid_at=timezone.now()
                )
            
            send_notification(
                booking.user,
                f'Booking {new_status.replace("_", " ").title()}',
                f'Your booking {booking.booking_id} status has been updated to {new_status.replace("_", " ").title()}.',
                'booking', 'bi-info-circle', f'/dashboard/booking/{booking.booking_id}/'
            )
            
            return JsonResponse({'success': True, 'message': f'Booking updated to {new_status}.'})
    return JsonResponse({'success': False})


@login_required
def admin_customers(request):
    """Admin customer management."""
    customers = User.objects.filter(
        is_staff=False, is_superuser=False
    ).order_by('-date_joined')
    
    search = request.GET.get('search', '')
    if search:
        customers = customers.filter(
            Q(username__icontains=search) | Q(email__icontains=search) |
            Q(first_name__icontains=search) | Q(last_name__icontains=search)
        )
    
    paginator = Paginator(customers, 20)
    page = request.GET.get('page', 1)
    customers_page = paginator.get_page(page)
    
    return render(request, 'admin/customers.html', {'customers': customers_page})


@login_required
def admin_staff(request):
    """Admin staff management."""
    staff = Staff.objects.select_related('user').all()
    
    if request.method == 'POST':
        # Create user first, then staff
        username = request.POST.get('username', '')
        email = request.POST.get('email', '')
        first_name = request.POST.get('first_name', '')
        last_name = request.POST.get('last_name', '')
        password = request.POST.get('password', 'staff@123')
        
        if username and email:
            user, created = User.objects.get_or_create(
                username=username,
                defaults={
                    'email': email,
                    'first_name': first_name,
                    'last_name': last_name,
                    'is_staff': True,
                }
            )
            if created:
                user.set_password(password)
                user.save()
            
            form = StaffForm(request.POST, request.FILES)
            if form.is_valid():
                staff_member = form.save(commit=False)
                staff_member.user = user
                staff_member.save()
                return JsonResponse({'success': True, 'message': 'Staff member added!'})
            return JsonResponse({'success': False, 'errors': form.errors})
    
    context = {'staff': staff, 'form': StaffForm()}
    return render(request, 'admin/staff.html', context)


@login_required
def admin_gallery(request):
    """Admin gallery management."""
    images = Gallery.objects.all()
    
    if request.method == 'POST':
        form = GalleryForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True, 'message': 'Image added!'})
        return JsonResponse({'success': False, 'errors': form.errors})
    
    context = {'images': images, 'form': GalleryForm()}
    return render(request, 'admin/gallery.html', context)


@login_required
def admin_restaurant(request):
    """Admin restaurant menu management."""
    menu_items = RestaurantMenu.objects.all()
    
    if request.method == 'POST':
        form = MenuItemForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True, 'message': 'Menu item added!'})
        return JsonResponse({'success': False, 'errors': form.errors})
    
    context = {'menu_items': menu_items, 'form': MenuItemForm()}
    return render(request, 'admin/restaurant.html', context)


@login_required
def admin_reviews(request):
    """Admin review moderation."""
    reviews = Review.objects.select_related('user', 'room').order_by('-created_at')
    
    paginator = Paginator(reviews, 20)
    page = request.GET.get('page', 1)
    reviews_page = paginator.get_page(page)
    
    return render(request, 'admin/reviews.html', {'reviews': reviews_page})


@login_required
def admin_review_action(request, pk):
    """Approve/reject/reply to review."""
    if request.method == 'POST':
        review = get_object_or_404(Review, pk=pk)
        action = request.POST.get('action', '')
        
        if action == 'approve':
            review.is_approved = True
            review.save(update_fields=['is_approved'])
        elif action == 'reject':
            review.is_approved = False
            review.save(update_fields=['is_approved'])
        elif action == 'reply':
            reply = request.POST.get('reply', '')
            review.reply = reply
            review.save(update_fields=['reply'])
        
        return JsonResponse({'success': True, 'message': 'Review updated!'})
    return JsonResponse({'success': False})


@login_required
def admin_payments(request):
    """Admin payment records."""
    payments = Payment.objects.select_related('booking', 'booking__user').order_by('-created_at')
    
    paginator = Paginator(payments, 20)
    page = request.GET.get('page', 1)
    payments_page = paginator.get_page(page)
    
    return render(request, 'admin/payments.html', {'payments': payments_page})


@login_required
def admin_contacts(request):
    """Admin contact messages."""
    messages_list = ContactMessage.objects.order_by('-created_at')
    
    if request.method == 'POST' and request.headers.get('X-Requested-With') == 'XMLHttpRequest':
        msg_id = request.POST.get('message_id')
        msg = get_object_or_404(ContactMessage, pk=msg_id)
        msg.is_read = True
        msg.save(update_fields=['is_read'])
        return JsonResponse({'success': True})
    
    paginator = Paginator(messages_list, 20)
    page = request.GET.get('page', 1)
    messages_page = paginator.get_page(page)
    
    return render(request, 'admin/contacts.html', {'messages': messages_page})


@login_required
def admin_offers(request):
    """Admin promotional offers management."""
    offers = Offer.objects.all()
    
    if request.method == 'POST':
        form = OfferForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return JsonResponse({'success': True, 'message': 'Offer created!'})
        return JsonResponse({'success': False, 'errors': form.errors})
    
    context = {'offers': offers, 'form': OfferForm()}
    return render(request, 'admin/offers.html', context)


@login_required
def admin_reports(request):
    """Admin reports and analytics."""
    today = timezone.now().date()
    
    # Revenue by month
    monthly_revenue = []
    for i in range(11, -1, -1):
        month = today.month - i
        year = today.year
        while month <= 0:
            month += 12
            year -= 1
        rev = Payment.objects.filter(
            status='completed', created_at__month=month, created_at__year=year
        ).aggregate(total=Sum('amount'))['total'] or 0
        monthly_revenue.append({
            'month': datetime(year, month, 1).strftime('%b %Y'),
            'revenue': float(rev),
        })
    
    # Room category popularity
    category_stats = RoomCategory.objects.annotate(
        booking_count=Count('rooms__bookings')
    ).values('name', 'booking_count').order_by('-booking_count')
    
    # Top rated rooms
    top_rooms = Room.objects.filter(is_active=True).order_by('-rating')[:10]
    
    context = {
        'monthly_revenue': json.dumps(monthly_revenue),
        'category_stats': json.dumps(list(category_stats)),
        'top_rooms': top_rooms,
    }
    return render(request, 'admin/reports.html', context)


@login_required
def admin_settings(request):
    """Admin website settings."""
    settings = WebsiteSettings.load()
    
    if request.method == 'POST':
        form = WebsiteSettingsForm(request.POST, request.FILES, instance=settings)
        if form.is_valid():
            form.save()
            if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                return JsonResponse({'success': True, 'message': 'Settings updated!'})
            return redirect('admin_settings')
    else:
        form = WebsiteSettingsForm(instance=settings)
    
    return render(request, 'admin/settings.html', {'form': form, 'settings': settings})


# =============================================================================
# ERROR HANDLERS
# =============================================================================

def error_404(request, exception):
    """Custom 404 error page."""
    return render(request, '404.html', status=404)


def error_500(request):
    """Custom 500 error page."""
    return render(request, '500.html', status=500)
