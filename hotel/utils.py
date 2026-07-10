"""
Hotel Management System — Utilities
====================================
Helper functions for pricing, notifications, invoice generation,
and the AI chatbot engine.
"""

import uuid
import io
from decimal import Decimal
from django.utils import timezone
from django.http import HttpResponse


# =============================================================================
# BOOKING PRICE CALCULATOR
# =============================================================================

def calculate_booking_price(room, check_in, check_out, coupon=None):
    """
    Calculate the complete booking price breakdown.
    
    Returns dict with: total_nights, room_price, subtotal, tax, discount, grand_total
    """
    from .models import WebsiteSettings
    
    total_nights = max((check_out - check_in).days, 1)
    room_price = room.effective_price
    subtotal = room_price * total_nights
    
    settings = WebsiteSettings.load()
    tax_percentage = settings.tax_percentage
    tax = (subtotal * tax_percentage) / Decimal('100')
    
    discount = Decimal('0')
    if coupon and coupon.is_valid:
        discount = coupon.calculate_discount(subtotal)
    
    grand_total = subtotal + tax - discount
    
    return {
        'total_nights': total_nights,
        'room_price': float(room_price),
        'subtotal': float(subtotal),
        'tax_percentage': float(tax_percentage),
        'tax': float(tax),
        'discount': float(discount),
        'grand_total': float(grand_total),
        'coupon_code': coupon.code if coupon else '',
    }


# =============================================================================
# BOOKING ID GENERATOR
# =============================================================================

def generate_booking_id():
    """Generate a unique booking ID."""
    return f"BK{timezone.now().strftime('%Y%m%d')}{uuid.uuid4().hex[:6].upper()}"


# =============================================================================
# NOTIFICATION SENDER
# =============================================================================

def send_notification(user, title, message, notification_type='system', icon='bi-bell', link=''):
    """Create a notification for a user."""
    from .models import Notification
    return Notification.objects.create(
        user=user,
        title=title,
        message=message,
        notification_type=notification_type,
        icon=icon,
        link=link,
    )


# =============================================================================
# INVOICE PDF GENERATOR
# =============================================================================

def generate_invoice_pdf(booking):
    """
    Generate a PDF invoice for a booking.
    Uses basic HTML-to-text approach that works without extra dependencies.
    """
    from .models import WebsiteSettings
    settings = WebsiteSettings.load()
    
    # Create a simple text-based invoice (no extra dependencies needed)
    buffer = io.BytesIO()
    
    content = f"""
{'=' * 60}
                    {settings.site_name}
                  TAX INVOICE / RECEIPT
{'=' * 60}

Invoice Number: {booking.invoice.invoice_number if hasattr(booking, 'invoice') and booking.invoice else 'N/A'}
Date: {timezone.now().strftime('%d/%m/%Y %H:%M')}

{'─' * 60}
GUEST DETAILS
{'─' * 60}
Name: {booking.user.get_full_name() or booking.user.username}
Email: {booking.user.email}
Booking ID: {booking.booking_id}

{'─' * 60}
BOOKING DETAILS
{'─' * 60}
Room: {booking.room.name} ({booking.room.room_number})
Category: {booking.room.category.name}
Check-in: {booking.check_in.strftime('%d/%m/%Y')}
Check-out: {booking.check_out.strftime('%d/%m/%Y')}
Adults: {booking.adults}
Children: {booking.children}
Total Nights: {booking.total_nights}

{'─' * 60}
PAYMENT SUMMARY
{'─' * 60}
Room Rate (per night):    Rs. {booking.room_price:>10,.2f}
Subtotal:                 Rs. {booking.subtotal:>10,.2f}
Tax ({settings.tax_percentage}%):              Rs. {booking.tax_amount:>10,.2f}
Discount:                -Rs. {booking.discount_amount:>10,.2f}
{'─' * 60}
GRAND TOTAL:              Rs. {booking.grand_total:>10,.2f}
{'─' * 60}

Status: {booking.get_status_display()}
Payment: {'Paid' if booking.is_paid else 'Pending'}

{'─' * 60}
HOTEL INFORMATION
{'─' * 60}
{settings.site_name}
{settings.address}
Phone: {settings.phone}
Email: {settings.email}

Check-in Time: {settings.check_in_time.strftime('%I:%M %p')}
Check-out Time: {settings.check_out_time.strftime('%I:%M %p')}

{'═' * 60}
Thank you for choosing {settings.site_name}!
We hope you enjoy your stay.
{'═' * 60}
"""
    
    buffer.write(content.encode('utf-8'))
    buffer.seek(0)
    
    response = HttpResponse(buffer.read(), content_type='text/plain')
    response['Content-Disposition'] = f'attachment; filename="Invoice_{booking.booking_id}.txt"'
    return response


# =============================================================================
# AI CHATBOT ENGINE
# =============================================================================

def chatbot_response(message):
    """
    Rule-based AI chatbot that responds to hotel-related queries.
    Uses keyword matching with predefined responses covering all
    required topics.
    """
    message_lower = message.lower().strip()
    
    # Greeting patterns
    greetings = ['hello', 'hi', 'hey', 'good morning', 'good afternoon', 'good evening', 'namaste']
    if any(g in message_lower for g in greetings):
        return {
            'message': "Hello! 👋 Welcome to The Royal Grand Hotel. I'm your AI assistant. How can I help you today?",
            'suggestions': ['Room Availability', 'Room Prices', 'Booking Help', 'Hotel Facilities']
        }
    
    # Room Availability
    if any(w in message_lower for w in ['available', 'availability', 'vacant', 'free room']):
        return {
            'message': "🏨 We have various rooms available across different categories:\n\n"
                       "• **Standard Rooms** — Starting from ₹3,000/night\n"
                       "• **Deluxe Rooms** — Starting from ₹5,000/night\n"
                       "• **Premium Suites** — Starting from ₹8,000/night\n"
                       "• **Presidential Suite** — Starting from ₹15,000/night\n\n"
                       "You can check real-time availability on our Rooms page or use the search feature on the homepage.",
            'suggestions': ['Room Prices', 'Book a Room', 'Room Facilities']
        }
    
    # Room Prices
    if any(w in message_lower for w in ['price', 'cost', 'rate', 'tariff', 'charge', 'expensive', 'cheap', 'budget']):
        return {
            'message': "💰 Our room rates vary by category and season:\n\n"
                       "• **Standard Room** — ₹3,000 - ₹4,500/night\n"
                       "• **Deluxe Room** — ₹5,000 - ₹7,000/night\n"
                       "• **Family Suite** — ₹7,000 - ₹10,000/night\n"
                       "• **Premium Suite** — ₹8,000 - ₹12,000/night\n"
                       "• **Presidential Suite** — ₹15,000 - ₹25,000/night\n\n"
                       "All rates include breakfast and complimentary WiFi. Special discounts available for extended stays!",
            'suggestions': ['Book a Room', 'Special Offers', 'Room Facilities']
        }
    
    # Booking Help
    if any(w in message_lower for w in ['book', 'booking', 'reserve', 'reservation']):
        return {
            'message': "📝 Here's how to book a room:\n\n"
                       "1. Browse our **Rooms** page\n"
                       "2. Select your preferred room\n"
                       "3. Choose check-in and check-out dates\n"
                       "4. Fill in guest details\n"
                       "5. Apply any promo code\n"
                       "6. Complete payment\n\n"
                       "You'll receive instant booking confirmation. Need help with a specific step?",
            'suggestions': ['Room Availability', 'Cancellation Policy', 'Check-in Time']
        }
    
    # Facilities
    if any(w in message_lower for w in ['facility', 'facilities', 'amenity', 'amenities', 'feature']):
        return {
            'message': "✨ Our world-class facilities include:\n\n"
                       "• 🏊 **Swimming Pool** — Temperature-controlled, open 6AM-10PM\n"
                       "• 🧖 **Luxury Spa** — Full-service treatments available\n"
                       "• 💪 **Fitness Center** — 24/7 access with modern equipment\n"
                       "• 🍽️ **Fine Dining Restaurant** — Multi-cuisine, open all day\n"
                       "• 📶 **Free High-Speed WiFi** — Available everywhere\n"
                       "• 🅿️ **Valet Parking** — Complimentary for guests\n"
                       "• 🧺 **Laundry Service** — Same-day service available\n"
                       "• 🛎️ **24/7 Room Service**\n"
                       "• 🏖️ **Conference Halls** — For events and meetings",
            'suggestions': ['Swimming Pool', 'Restaurant', 'Spa', 'Gym']
        }
    
    # Restaurant
    if any(w in message_lower for w in ['restaurant', 'food', 'dining', 'eat', 'menu', 'breakfast', 'lunch', 'dinner']):
        return {
            'message': "🍽️ **The Grand Restaurant**\n\n"
                       "• **Breakfast**: 7:00 AM - 10:30 AM (Buffet)\n"
                       "• **Lunch**: 12:30 PM - 3:00 PM\n"
                       "• **Dinner**: 7:00 PM - 11:00 PM\n\n"
                       "We offer multi-cuisine menu including Indian, Continental, Chinese, and Italian dishes. "
                       "Room service is available 24/7. Special dietary requirements can be accommodated.",
            'suggestions': ['Room Service', 'Menu', 'Special Diet']
        }
    
    # Swimming Pool
    if any(w in message_lower for w in ['swim', 'pool', 'swimming']):
        return {
            'message': "🏊 **Swimming Pool**\n\n"
                       "• **Timing**: 6:00 AM - 10:00 PM\n"
                       "• Temperature-controlled infinity pool\n"
                       "• Separate kids' pool available\n"
                       "• Poolside bar & snacks\n"
                       "• Towels provided\n"
                       "• Trained lifeguard on duty\n\n"
                       "Pool access is complimentary for all hotel guests!",
            'suggestions': ['Spa', 'Gym', 'Facilities']
        }
    
    # Spa
    if any(w in message_lower for w in ['spa', 'massage', 'wellness', 'treatment']):
        return {
            'message': "🧖 **Royal Spa & Wellness Center**\n\n"
                       "• **Timing**: 9:00 AM - 9:00 PM\n"
                       "• Swedish Massage, Thai Massage, Aromatherapy\n"
                       "• Facial Treatments & Body Wraps\n"
                       "• Steam Room & Sauna\n"
                       "• Couple's spa packages available\n\n"
                       "Pre-booking recommended. 20% discount for hotel guests!",
            'suggestions': ['Book Spa', 'Gym', 'Pool']
        }
    
    # Gym
    if any(w in message_lower for w in ['gym', 'fitness', 'exercise', 'workout']):
        return {
            'message': "💪 **Fitness Center**\n\n"
                       "• **Timing**: 24/7 Access\n"
                       "• Modern cardio & strength equipment\n"
                       "• Personal trainer available (on request)\n"
                       "• Yoga sessions every morning at 6 AM\n"
                       "• Fresh towels & water provided\n\n"
                       "Complimentary for all hotel guests!",
            'suggestions': ['Spa', 'Pool', 'Facilities']
        }
    
    # Check-in / Check-out Time
    if any(w in message_lower for w in ['check-in', 'checkin', 'check in']):
        return {
            'message': "🕐 **Check-in Information**\n\n"
                       "• **Standard Check-in**: 2:00 PM\n"
                       "• **Early Check-in**: Available on request (subject to availability)\n"
                       "• **Late Check-in**: Available 24/7\n\n"
                       "Please carry a valid government ID for verification. "
                       "Express check-in available for returning guests!",
            'suggestions': ['Check-out Time', 'Booking Help', 'ID Required']
        }
    
    if any(w in message_lower for w in ['check-out', 'checkout', 'check out']):
        return {
            'message': "🕐 **Check-out Information**\n\n"
                       "• **Standard Check-out**: 12:00 PM (Noon)\n"
                       "• **Late Check-out**: Available up to 3:00 PM (charges may apply)\n"
                       "• **Express Check-out**: Available at the front desk\n\n"
                       "Please ensure all valuables are collected from the room safe.",
            'suggestions': ['Check-in Time', 'Booking Help', 'Payment']
        }
    
    # Address / Location
    if any(w in message_lower for w in ['address', 'location', 'where', 'direction', 'map', 'reach']):
        return {
            'message': "📍 **Hotel Location**\n\n"
                       "**The Royal Grand Hotel**\n"
                       "123 Royal Avenue, Marine Drive\n"
                       "Mumbai, Maharashtra 400001, India\n\n"
                       "📞 Phone: +91 98765 43210\n"
                       "📧 Email: info@royalgrandhotel.com\n\n"
                       "**Nearby Landmarks:**\n"
                       "• 5 min from Marine Drive\n"
                       "• 15 min from Mumbai Airport\n"
                       "• 10 min from CST Railway Station",
            'suggestions': ['Airport Pickup', 'Parking', 'Contact Us']
        }
    
    # Parking
    if any(w in message_lower for w in ['parking', 'park', 'car', 'vehicle']):
        return {
            'message': "🅿️ **Parking Facilities**\n\n"
                       "• **Valet Parking**: Complimentary for hotel guests\n"
                       "• **Self-Parking**: Available in basement (200+ spots)\n"
                       "• **Covered Parking**: Yes, 24/7 security\n"
                       "• **EV Charging**: Available for electric vehicles\n\n"
                       "Day visitors: ₹100/hour",
            'suggestions': ['Airport Pickup', 'Location', 'Facilities']
        }
    
    # WiFi
    if any(w in message_lower for w in ['wifi', 'wi-fi', 'internet', 'network']):
        return {
            'message': "📶 **WiFi Information**\n\n"
                       "• **High-speed WiFi**: Complimentary for all guests\n"
                       "• **Speed**: Up to 100 Mbps\n"
                       "• **Coverage**: All rooms, lobby, restaurant, pool area\n"
                       "• **Connect**: Select 'RoyalGrand_Guest' network\n"
                       "• **Password**: Available at the front desk\n\n"
                       "Business center with wired connections also available.",
            'suggestions': ['Facilities', 'Room Service', 'Contact Us']
        }
    
    # Refund Policy
    if any(w in message_lower for w in ['refund', 'money back']):
        return {
            'message': "💰 **Refund Policy**\n\n"
                       "• **Full Refund**: Cancellation 48+ hours before check-in\n"
                       "• **50% Refund**: Cancellation 24-48 hours before check-in\n"
                       "• **No Refund**: Cancellation less than 24 hours\n"
                       "• **Refund Processing**: 5-7 business days to original payment method\n\n"
                       "For special circumstances, please contact our front desk.",
            'suggestions': ['Cancellation Policy', 'Contact Us', 'Booking Help']
        }
    
    # Cancellation Policy
    if any(w in message_lower for w in ['cancel', 'cancellation']):
        return {
            'message': "❌ **Cancellation Policy**\n\n"
                       "• **Free Cancellation**: Up to 48 hours before check-in\n"
                       "• **Late Cancellation**: 50% charge (24-48 hours)\n"
                       "• **No-Show**: Full charge applies\n"
                       "• **Group Bookings**: Special cancellation terms apply\n\n"
                       "You can cancel your booking from the Customer Dashboard or contact us directly.",
            'suggestions': ['Refund Policy', 'Booking Help', 'Contact Us']
        }
    
    # Customer Support
    if any(w in message_lower for w in ['support', 'help', 'contact', 'complaint', 'issue', 'problem']):
        return {
            'message': "📞 **Customer Support**\n\n"
                       "We're here to help 24/7!\n\n"
                       "• **Phone**: +91 98765 43210\n"
                       "• **Email**: support@royalgrandhotel.com\n"
                       "• **WhatsApp**: +91 98765 43210\n"
                       "• **Front Desk**: Available 24/7\n\n"
                       "You can also reach us through the Contact page on our website.",
            'suggestions': ['Booking Help', 'Location', 'Facilities']
        }
    
    # Thank you / Bye
    if any(w in message_lower for w in ['thank', 'thanks', 'bye', 'goodbye', 'see you']):
        return {
            'message': "Thank you for chatting with us! 😊 We look forward to welcoming you at The Royal Grand Hotel. Have a wonderful day! 🌟",
            'suggestions': ['Book a Room', 'Room Availability', 'Contact Us']
        }
    
    # Airport Pickup
    if any(w in message_lower for w in ['airport', 'pickup', 'transfer', 'cab', 'taxi']):
        return {
            'message': "✈️ **Airport Transfer Service**\n\n"
                       "• **Airport Pickup**: ₹1,500 (sedan) / ₹2,500 (SUV)\n"
                       "• **Airport Drop**: Same rates\n"
                       "• **Available 24/7**\n"
                       "• Pre-booking recommended\n\n"
                       "Contact front desk or mention in your booking's special request.",
            'suggestions': ['Parking', 'Location', 'Booking Help']
        }
    
    # Offers / Discount
    if any(w in message_lower for w in ['offer', 'discount', 'deal', 'promo', 'coupon']):
        return {
            'message': "🎉 **Current Offers**\n\n"
                       "• **WELCOME20**: 20% off on first booking\n"
                       "• **SUMMER15**: 15% off on summer stays\n"
                       "• **LONGSTAY**: 25% off for 5+ night stays\n"
                       "• **HONEYMOON**: Special honeymoon package\n\n"
                       "Apply promo codes during checkout. Visit our Offers page for more details!",
            'suggestions': ['Book a Room', 'Room Prices', 'Facilities']
        }
    
    # Default response
    return {
        'message': "I appreciate your question! While I may not have a specific answer for that, "
                   "I'd love to help you with:\n\n"
                   "• 🏨 Room availability & pricing\n"
                   "• 📝 Booking assistance\n"
                   "• ✨ Hotel facilities & amenities\n"
                   "• 📍 Location & directions\n"
                   "• 📞 Customer support\n\n"
                   "Feel free to ask about any of these topics!",
        'suggestions': ['Room Availability', 'Facilities', 'Booking Help', 'Contact Us']
    }
