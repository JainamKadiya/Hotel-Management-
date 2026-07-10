import os
import uuid
from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from django.utils.text import slugify
from django.utils import timezone
from datetime import timedelta, time, date
from decimal import Decimal

from hotel.models import (
    WebsiteSettings, RoomCategory, Room, FAQ, Testimonial, Gallery,
    RestaurantMenu, Offer, Staff, Review, Booking, Payment, CustomerProfile
)

class Command(BaseCommand):
    help = 'Seeds database with initial data for Hotel Exotic in Ahmedabad'

    def handle(self, *args, **options):
        self.stdout.write('Seeding database...')

        # 1. Create Superuser if not exists
        if not User.objects.filter(username='admin').exists():
            User.objects.create_superuser('admin', 'admin@exotichotel.com', 'admin123', first_name='Hotel', last_name='Admin')
            self.stdout.write('Superuser created: admin / admin123')

        # 2. Website Settings
        settings = WebsiteSettings.load()
        settings.site_name = "Hotel Exotic"
        settings.tagline = "A premium luxury hotel experience in Ahmedabad"
        settings.phone = "098981 56030"
        settings.email = "contact@exotichotel.com"
        settings.address = "Anar complex, Darpan Cir, beside avron hospital, near naranpura, Rangupavan Society, Sardar Patel Colony, Sundar Nagar, Naranpura, Ahmedabad, Gujarat 380009"
        settings.about = "Hotel Exotic offers upscale multi-cuisine dining, premium luxury accommodation, and dedicated 24/7 service. Situated in Naranpura, Ahmedabad, we are near Darpan Circle and beside Avron Hospital."
        settings.check_in_time = time(14, 0)  # 2:00 PM
        settings.check_out_time = time(12, 0)  # 12:00 PM
        settings.tax_percentage = Decimal('18.00')
        settings.facebook = "https://facebook.com/exotichotel"
        settings.instagram = "https://instagram.com/exotichotel"
        settings.google_map_embed = ""
        settings.save()
        self.stdout.write('Website settings seeded.')

        # 3. Room Categories
        cats = [
            ("Standard Room", "standard-room", "Comfortable budget friendly standard rooms with essential amenities.", 3000, "bi-door-closed"),
            ("Deluxe Suite", "deluxe-suite", "Premium rooms featuring luxurious bed, spacious balcony, and garden views.", 5000, "bi-gem"),
            ("Presidential Suite", "presidential-suite", "The absolute summit of luxury, with a private lounge and panoramic skyline views.", 9500, "bi-award"),
        ]
        for name, slug, desc, price, icon in cats:
            RoomCategory.objects.get_or_create(
                slug=slug,
                defaults={
                    'name': name,
                    'description': desc,
                    'base_price': Decimal(price),
                    'icon': icon,
                    'is_active': True
                }
            )
        self.stdout.write('Room categories seeded.')

        # 4. Rooms (with breakfast_included on 2 rooms)
        cat_std = RoomCategory.objects.get(slug='standard-room')
        cat_dlx = RoomCategory.objects.get(slug='deluxe-suite')
        cat_prd = RoomCategory.objects.get(slug='presidential-suite')

        rooms_data = [
            ("101", "Cozy Standard Room", "cozy-standard-room", cat_std, 3000, "Private bathroom with hot water shower, high speed WiFi access.", "https://images.unsplash.com/photo-1631049307264-da0ec9d70304?w=800", False),
            ("102", "Smart Business Standard", "smart-business-standard", cat_std, 3500, "Perfect for business travelers. Air conditioning and free high speed internet included.", "https://images.unsplash.com/photo-1618773928121-c32242e63f39?w=800", False),
            ("201", "Premium Deluxe Suite", "premium-deluxe-suite", cat_dlx, 5000, "Comes with premium balcony overlooking Ahmedabad Naranpura landscape, flat screen TV. Breakfast included.", "https://images.unsplash.com/photo-1590490360182-c33d57733427?w=800", True),
            ("202", "Luxury Executive Suite", "luxury-executive-suite", cat_dlx, 5500, "Beautiful interiors, minibar, large double bed, full laundry services available.", "https://images.unsplash.com/photo-1566665797739-1674de7a421a?w=800", False),
            ("301", "Royal Presidential Suite", "royal-presidential-suite", cat_prd, 9500, "Fully air conditioned premium suite with coffee maker, jacuzzi, private lounge. Complimentary breakfast included.", "https://images.unsplash.com/photo-1582719478250-c89cae4db85b?w=800", True),
        ]

        for num, name, slug, cat, price, desc, img_url, breakfast in rooms_data:
            room, created = Room.objects.get_or_create(
                room_number=num,
                defaults={
                    'name': name,
                    'slug': slug,
                    'category': cat,
                    'price': Decimal(price),
                    'short_description': desc[:280],
                    'description': desc,
                    'capacity_adults': 2,
                    'capacity_children': 1,
                    'bed_type': 'king',
                    'status': 'available',
                    'featured': True,
                    'rating': Decimal('4.6'),
                    'total_reviews': 25,
                    'is_active': True,
                    'breakfast_included': breakfast,
                }
            )
            # Update existing rooms to set breakfast_included
            if not created and breakfast:
                room.breakfast_included = True
                room.save()
        self.stdout.write('Rooms seeded (2 with breakfast included).')

        # 5. FAQs
        faqs = [
            ("What are the check-in and check-out times?", "Check-in time is at 2:00 PM and check-out is at 12:00 PM. Early check-in can be requested.", "general"),
            ("Does the hotel offer parking facilities?", "Yes, we provide complimentary parking space for our guests.", "facilities"),
            ("Is Wi-Fi free at Hotel Exotic?", "Yes, high-speed Wi-Fi is completely free of charge throughout the property.", "facilities"),
            ("Can I cancel my booking?", "Yes, free cancellation is available up to 24 hours before check-in. After that, the first night's charges will apply.", "booking"),
            ("Do you offer room service?", "Yes, 24-hour in-room dining is available. You can order from our full restaurant menu directly from your room.", "facilities"),
            ("Is breakfast included in the room rate?", "Breakfast is included with our Deluxe and Presidential suites. Standard rooms can add breakfast for an extra charge.", "rooms"),
        ]
        for q, a, cat in faqs:
            FAQ.objects.get_or_create(question=q, defaults={'answer': a, 'category': cat, 'is_active': True})
        self.stdout.write('FAQs seeded.')

        # 6. Gallery
        gallery_items = [
            ("Hotel Building Night View", "https://images.unsplash.com/photo-1542314831-c6a4d27ce66f?w=800", "exterior"),
            ("Premium Dining Area", "https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=800", "restaurant"),
            ("Exotic Food Platter", "https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=800", "restaurant"),
            ("Spacious Deluxe Room", "https://images.unsplash.com/photo-1590490360182-c33d57733427?w=800", "rooms"),
            ("Luxury Suite Interior", "https://images.unsplash.com/photo-1566665797739-1674de7a421a?w=800", "rooms"),
            ("State-of-the-Art Gym", "https://images.unsplash.com/photo-1534438327276-14e5300c3a48?w=800", "gym"),
            ("Infinity Swimming Pool", "https://images.unsplash.com/photo-1576013551627-0cc20b96c2a7?w=800", "pool"),
            ("Wellness & Spa Center", "https://images.unsplash.com/photo-1544161515-4ab6ce6db874?w=800", "spa"),
            ("Grand Conference Hall", "https://images.unsplash.com/photo-1517457373958-b7bdd4587205?w=800", "events"),
            ("Elegant Reception Area", "https://images.unsplash.com/photo-1582719478250-c89cae4db85b?w=800", "lobby"),
        ]
        for title, url, cat in gallery_items:
            Gallery.objects.get_or_create(title=title, defaults={'image_url': url, 'category': cat, 'featured': True})
        self.stdout.write('Gallery seeded.')

        # 7. Testimonials
        testimonials = [
            ("Ramesh Patel", "Frequent Traveler", "Excellent hotel near Naranpura Darpan Circle. Very clean rooms and quick service.", 5),
            ("Sophia Loren", "Leisure Guest", "Staff is extremely professional. The multi-cuisine dining options are fantastic.", 5),
            ("Arjun Mehta", "Business Traveler", "Great location for corporate visits. Fast WiFi and comfortable business rooms.", 4),
        ]
        for name, des, msg, rate in testimonials:
            Testimonial.objects.get_or_create(name=name, defaults={'designation': des, 'message': msg, 'rating': rate})
        self.stdout.write('Testimonials seeded.')

        # 8. Offers
        Offer.objects.get_or_create(
            code="WELCOME20",
            defaults={
                'title': "Welcome Coupon",
                'description': "Get flat 20% off on your first booking with us.",
                'discount_type': "percentage",
                'discount_value': Decimal('20.00'),
                'valid_from': timezone.now() - timedelta(days=5),
                'valid_until': timezone.now() + timedelta(days=60),
                'usage_limit': 1000,
                'is_active': True
            }
        )
        self.stdout.write('Offers seeded.')

        # =====================================================================
        # 9. STAFF MEMBERS (Filling the empty Admin Panel section)
        # =====================================================================
        admin_user = User.objects.get(username='admin')
        staff_data = [
            ("Rajesh Kumar", "rajesh.kumar", "EMP001", "management", "General Manager", "Morning (6AM - 2PM)", "morning", "098981 00001", Decimal('85000')),
            ("Priya Sharma", "priya.sharma", "EMP002", "front_desk", "Front Desk Supervisor", "Morning (6AM - 2PM)", "morning", "098981 00002", Decimal('35000')),
            ("Amit Verma", "amit.verma", "EMP003", "housekeeping", "Head Housekeeper", "Morning (6AM - 2PM)", "morning", "098981 00003", Decimal('28000')),
            ("Sunita Desai", "sunita.desai", "EMP004", "kitchen", "Executive Chef", "Morning (6AM - 2PM)", "morning", "098981 00004", Decimal('55000')),
            ("Vikram Singh", "vikram.singh", "EMP005", "security", "Chief Security Officer", "Night (10PM - 6AM)", "night", "098981 00005", Decimal('30000')),
            ("Meera Joshi", "meera.joshi", "EMP006", "spa", "Spa Manager", "Afternoon (2PM - 10PM)", "afternoon", "098981 00006", Decimal('32000')),
        ]
        for full_name, username, emp_id, dept, position, shift_label, shift_val, phone, salary in staff_data:
            first, last = full_name.split(' ', 1)
            user, _ = User.objects.get_or_create(
                username=username,
                defaults={'first_name': first, 'last_name': last, 'email': f'{username}@exotichotel.com', 'is_staff': True}
            )
            if _ :
                user.set_password('staff123')
                user.save()
            Staff.objects.get_or_create(
                employee_id=emp_id,
                defaults={
                    'user': user,
                    'department': dept,
                    'position': position,
                    'phone': phone,
                    'salary': salary,
                    'shift': shift_val,
                    'is_active': True,
                    'bio': f'{full_name} serves as {position} at Hotel Exotic, Ahmedabad.',
                }
            )
        self.stdout.write('Staff members seeded.')

        # =====================================================================
        # 10. RESTAURANT MENU ITEMS (Filling the empty Admin Panel section)
        # =====================================================================
        menu_data = [
            ("Paneer Tikka", "starters", "Marinated cottage cheese cubes grilled in tandoor with spices.", Decimal('320'), "https://images.unsplash.com/photo-1567188040759-fb8a883dc6d6?w=400", True, 2, True, 15),
            ("Chicken Seekh Kebab", "starters", "Juicy minced chicken kebabs with aromatic herbs and spices.", Decimal('380'), "https://images.unsplash.com/photo-1599487488170-d11ec9c172f0?w=400", False, 3, True, 20),
            ("Veg Manchurian", "starters", "Crispy vegetable balls tossed in a spicy Indo-Chinese sauce.", Decimal('260'), "https://images.unsplash.com/photo-1645696301019-35adcc18fc04?w=400", True, 2, False, 18),
            ("Butter Chicken", "main_course", "Tandoori chicken in a rich, creamy tomato-based gravy.", Decimal('420'), "https://images.unsplash.com/photo-1603894584373-5ac82b2ae398?w=400", False, 2, True, 25),
            ("Dal Makhani", "main_course", "Slow-cooked black lentils with butter and cream, a North Indian classic.", Decimal('300'), "https://images.unsplash.com/photo-1546833999-b9f581a1996d?w=400", True, 1, True, 30),
            ("Biryani (Hyderabadi)", "main_course", "Aromatic basmati rice layered with tender marinated meat and saffron.", Decimal('450'), "https://images.unsplash.com/photo-1563379091339-03b21ab4a4f8?w=400", False, 3, True, 35),
            ("Palak Paneer", "main_course", "Fresh spinach puree with soft cottage cheese cubes.", Decimal('320'), "https://images.unsplash.com/photo-1618449840665-9ed506d73a34?w=400", True, 1, False, 20),
            ("Gulab Jamun", "desserts", "Deep-fried milk dumplings soaked in cardamom-infused sugar syrup.", Decimal('180'), "https://images.unsplash.com/photo-1666190020509-c51fe4d0d5a1?w=400", True, 0, True, 10),
            ("Chocolate Lava Cake", "desserts", "Warm chocolate cake with a molten center, served with ice cream.", Decimal('350'), "https://images.unsplash.com/photo-1624353365286-3f8d62daad51?w=400", True, 0, True, 15),
            ("Fresh Lime Soda", "beverages", "Refreshing lime soda with mint, available sweet or salty.", Decimal('120'), "https://images.unsplash.com/photo-1513558161293-cdaf765ed514?w=400", True, 0, False, 5),
            ("Masala Chai", "beverages", "Authentic Indian spiced tea brewed with fresh cardamom and ginger.", Decimal('80'), "https://images.unsplash.com/photo-1564890369478-c89ca6d9cde9?w=400", True, 0, True, 8),
            ("Cold Coffee", "beverages", "Chilled coffee blended with ice cream and chocolate drizzle.", Decimal('200'), "https://images.unsplash.com/photo-1461023058943-07fcbe16d735?w=400", True, 0, False, 5),
        ]
        for name, cat, desc, price, img, veg, spicy, popular, prep in menu_data:
            RestaurantMenu.objects.get_or_create(
                name=name,
                defaults={
                    'category': cat,
                    'description': desc,
                    'price': price,
                    'image_url': img,
                    'vegetarian': veg,
                    'spicy_level': spicy,
                    'is_available': True,
                    'is_popular': popular,
                    'preparation_time': prep,
                }
            )
        self.stdout.write('Restaurant menu items seeded.')

        # =====================================================================
        # 11. SAMPLE CUSTOMER, BOOKINGS, REVIEWS, & PAYMENTS
        # =====================================================================
        # Create 2 sample customers
        sample_customers = [
            ("john_doe", "John", "Doe", "john@example.com"),
            ("jane_smith", "Jane", "Smith", "jane@example.com"),
        ]
        for uname, first, last, email in sample_customers:
            user, created = User.objects.get_or_create(
                username=uname,
                defaults={'first_name': first, 'last_name': last, 'email': email}
            )
            if created:
                user.set_password('customer123')
                user.save()
                CustomerProfile.objects.get_or_create(user=user, defaults={'phone': '9876543210'})

        # Create sample bookings
        room_201 = Room.objects.filter(room_number='201').first()
        room_301 = Room.objects.filter(room_number='301').first()
        john = User.objects.get(username='john_doe')
        jane = User.objects.get(username='jane_smith')

        bookings_data = [
            (john, room_201, date.today() - timedelta(days=10), date.today() - timedelta(days=7), 'checked_out', True),
            (jane, room_301, date.today() - timedelta(days=5), date.today() - timedelta(days=2), 'checked_out', True),
            (john, room_301, date.today() + timedelta(days=5), date.today() + timedelta(days=8), 'confirmed', True),
        ]

        for user, room, ci, co, status, paid in bookings_data:
            if room and not Booking.objects.filter(user=user, room=room, check_in=ci).exists():
                booking = Booking(
                    user=user,
                    room=room,
                    check_in=ci,
                    check_out=co,
                    adults=2,
                    children=0,
                    room_price=room.price,
                    status=status,
                    is_paid=paid,
                )
                booking.save()

                # Create payment for this booking
                Payment.objects.get_or_create(
                    booking=booking,
                    defaults={
                        'amount': booking.grand_total,
                        'method': 'upi',
                        'status': 'completed' if paid else 'pending',
                        'transaction_id': f'TXN{uuid.uuid4().hex[:10].upper()}',
                    }
                )
        self.stdout.write('Sample bookings & payments seeded.')

        # Create sample reviews
        reviews_data = [
            (john, room_201, 5, "Amazing Stay!", "The Premium Deluxe Suite exceeded all our expectations. Breakfast was delicious and the view from the balcony was breathtaking."),
            (jane, room_301, 5, "Truly Presidential", "The Royal Presidential Suite is world-class. The jacuzzi, the private lounge — everything was absolutely perfect."),
            (john, room_301, 4, "Great for Special Occasions", "We booked for our anniversary and the staff went above and beyond to make it memorable. Highly recommended!"),
        ]
        for user, room, rating, title, comment in reviews_data:
            if room:
                Review.objects.get_or_create(
                    user=user,
                    room=room,
                    defaults={
                        'rating': rating,
                        'title': title,
                        'comment': comment,
                        'is_approved': True,
                    }
                )
        self.stdout.write('Sample reviews seeded.')

        self.stdout.write(self.style.SUCCESS('=== Database Seeding Completed Successfully! ==='))
