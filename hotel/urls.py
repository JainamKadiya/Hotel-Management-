"""
Hotel Management System — URLs
================================
URL patterns routing to public pages, AJAX authentication, customer dashboard,
admin dashboard, and API endpoints.
"""

from django.urls import path
from . import views

urlpatterns = [
    # Public Pages
    path('', views.home, name='home'),
    path('rooms/', views.rooms_list, name='rooms_list'),
    path('room/<slug:slug>/', views.room_detail, name='room_detail'),
    path('restaurant/', views.restaurant_view, name='restaurant'),
    path('gallery/', views.gallery_view, name='gallery'),
    path('about/', views.about_view, name='about'),
    path('contact/', views.contact_view, name='contact'),
    
    # AJAX Authentication
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    
    # Customer Dashboard
    path('dashboard/', views.customer_dashboard, name='customer_dashboard'),
    path('dashboard/bookings/', views.customer_bookings, name='customer_bookings'),
    path('dashboard/booking/<str:booking_id>/', views.customer_booking_detail, name='customer_booking_detail'),
    path('dashboard/profile/', views.customer_profile, name='customer_profile'),
    path('dashboard/wishlist/', views.customer_wishlist, name='customer_wishlist'),
    path('dashboard/reviews/', views.customer_reviews, name='customer_reviews'),
    path('dashboard/notifications/', views.customer_notifications, name='customer_notifications'),
    path('dashboard/notification/<int:pk>/read/', views.mark_notification_read, name='mark_notification_read'),
    
    # Booking System (AJAX)
    path('room/<slug:slug>/book/', views.book_room, name='book_room'),
    path('booking/<str:booking_id>/cancel/', views.cancel_booking, name='cancel_booking'),
    path('booking/<str:booking_id>/invoice/', views.download_invoice, name='download_invoice'),
    path('room/<slug:slug>/submit-review/', views.submit_review, name='submit_review'),
    
    # API Endpoints (AJAX / JSON)
    path('api/rooms/search/', views.api_search_rooms, name='api_search_rooms'),
    path('api/rooms/check-availability/', views.api_check_availability, name='api_check_availability'),
    path('api/rooms/calculate-price/', views.api_calculate_price, name='api_calculate_price'),
    path('api/chatbot/', views.api_chatbot, name='api_chatbot'),
    path('api/wishlist/toggle/', views.api_toggle_wishlist, name='api_toggle_wishlist'),
    path('api/coupon/apply/', views.api_apply_coupon, name='api_apply_coupon'),
    
    # Admin Dashboard Overview
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    
    # Admin Manage Rooms
    path('admin-dashboard/rooms/', views.admin_rooms, name='admin_rooms'),
    path('admin-dashboard/rooms/<int:pk>/edit/', views.admin_room_edit, name='admin_room_edit'),
    path('admin-dashboard/rooms/<int:pk>/delete/', views.admin_room_delete, name='admin_room_delete'),
    
    # Admin Manage Categories
    path('admin-dashboard/categories/', views.admin_categories, name='admin_categories'),
    
    # Admin Manage Bookings
    path('admin-dashboard/bookings/', views.admin_bookings, name='admin_bookings'),
    path('admin-dashboard/bookings/<int:pk>/update/', views.admin_booking_update, name='admin_booking_update'),
    
    # Admin Manage Customers
    path('admin-dashboard/customers/', views.admin_customers, name='admin_customers'),
    
    # Admin Manage Staff
    path('admin-dashboard/staff/', views.admin_staff, name='admin_staff'),
    
    # Admin Manage Gallery
    path('admin-dashboard/gallery/', views.admin_gallery, name='admin_gallery'),
    
    # Admin Manage Restaurant
    path('admin-dashboard/restaurant/', views.admin_restaurant, name='admin_restaurant'),
    
    # Admin Manage Reviews
    path('admin-dashboard/reviews/', views.admin_reviews, name='admin_reviews'),
    path('admin-dashboard/reviews/<int:pk>/action/', views.admin_review_action, name='admin_review_action'),
    
    # Admin Manage Payments
    path('admin-dashboard/payments/', views.admin_payments, name='admin_payments'),
    
    # Admin Contact Messages
    path('admin-dashboard/contacts/', views.admin_contacts, name='admin_contacts'),
    
    # Admin Manage Offers
    path('admin-dashboard/offers/', views.admin_offers, name='admin_offers'),
    
    # Admin Reports
    path('admin-dashboard/reports/', views.admin_reports, name='admin_reports'),
    
    # Admin Settings
    path('admin-dashboard/settings/', views.admin_settings, name='admin_settings'),
]
