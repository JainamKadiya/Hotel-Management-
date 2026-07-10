import os
import django
from django.conf import settings

# Setup Django environment
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'hotelmanagement.settings')
try:
    django.setup()
except Exception as e:
    pass

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.graphics.shapes import Drawing, Rect, String, Line, Group, Polygon
from reportlab.pdfgen import canvas

# Define premium theme colors
PRIMARY_NAVY = colors.HexColor('#1E3A8A')
GOLD = colors.HexColor('#D4AF37')
DARK_NEUTRAL = colors.HexColor('#1B1C1C')
LIGHT_NEUTRAL = colors.HexColor('#F8F9FA')
BORDER_COLOR = colors.HexColor('#E5E7EB')
ACCENT_GREEN = colors.HexColor('#10B981')
ACCENT_RED = colors.HexColor('#EF4444')

class NumberedCanvas(canvas.Canvas):
    """Two-pass canvas to dynamically compute and render total page count and professional headers/footers."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count):
        self.saveState()
        
        # Don't draw headers/footers on the cover page (Page 1)
        if self._pageNumber > 1:
            # Header
            self.setFont("Helvetica-Bold", 8)
            self.setFillColor(PRIMARY_NAVY)
            self.drawString(54, 750, "HOTEL EXOTIC — DATABASE ARCHITECTURE & ER DIAGRAMS")
            self.setStrokeColor(GOLD)
            self.setLineWidth(0.5)
            self.line(54, 742, letter[0]-54, 742)
            
            # Footer
            self.setFont("Helvetica", 8)
            self.setFillColor(colors.HexColor('#6B7280'))
            self.drawString(54, 36, "CONFIDENTIAL — FOR INTERNAL USE ONLY")
            page_text = f"Page {self._pageNumber} of {page_count}"
            self.drawRightString(letter[0]-54, 36, page_text)
            self.setStrokeColor(BORDER_COLOR)
            self.line(54, 48, letter[0]-54, 48)
            
        self.restoreState()

def create_er_diagram_core():
    """Generates the drawing for the Core Booking System ER Diagram."""
    d = Drawing(500, 260)
    
    # helper for drawing entity boxes
    def draw_entity(name, fields, x, y, width, height, pk_count=1):
        g = Group()
        # Header
        g.add(Rect(x, y + height - 20, width, 20, fillColor=PRIMARY_NAVY, strokeColor=GOLD, strokeWidth=1, rx=3, ry=3))
        g.add(String(x + 8, y + height - 14, name, fontName="Helvetica-Bold", fontSize=9, fillColor=colors.white))
        # Body
        g.add(Rect(x, y, width, height - 20, fillColor=LIGHT_NEUTRAL, strokeColor=BORDER_COLOR, strokeWidth=1, rx=3, ry=3))
        
        # Fields
        curr_y = y + height - 32
        for idx, field in enumerate(fields):
            is_pk = idx < pk_count
            font = "Helvetica-Bold" if is_pk else "Helvetica"
            color = GOLD if is_pk else DARK_NEUTRAL
            prefix = "🔑 " if is_pk else "   "
            g.add(String(x + 6, curr_y, f"{prefix}{field}", fontName=font, fontSize=7.5, fillColor=color))
            curr_y -= 11
        return g

    # Entity 1: User
    d.add(draw_entity("User (Auth)", ["id (PK)", "username", "email", "password", "is_staff"], 20, 160, 90, 80))
    # Entity 2: CustomerProfile
    d.add(draw_entity("CustomerProfile", ["id (PK)", "user_id (FK)", "phone", "address", "gender"], 150, 160, 110, 80))
    # Entity 3: Booking
    d.add(draw_entity("Booking", ["id (PK)", "booking_id", "user_id (FK)", "room_id (FK)", "check_in", "check_out", "grand_total"], 300, 120, 120, 110))
    # Entity 4: Room
    d.add(draw_entity("Room", ["id (PK)", "room_number", "category_id (FK)", "price", "status"], 150, 30, 120, 80))
    # Entity 5: RoomCategory
    d.add(draw_entity("RoomCategory", ["id (PK)", "name", "slug", "base_price"], 20, 30, 100, 70))
    # Entity 6: Payment
    d.add(draw_entity("Payment", ["id (PK)", "booking_id (FK)", "amount", "status"], 410, 10, 80, 70))

    # Relationships Lines
    # User -> CustomerProfile (1:1)
    d.add(Line(110, 200, 150, 200, strokeColor=GOLD, strokeWidth=1.2))
    # User -> Booking (1:N)
    d.add(Line(110, 180, 300, 180, strokeColor=PRIMARY_NAVY, strokeWidth=1))
    # RoomCategory -> Room (1:N)
    d.add(Line(120, 65, 150, 65, strokeColor=PRIMARY_NAVY, strokeWidth=1))
    # Room -> Booking (1:N)
    d.add(Line(270, 70, 300, 130, strokeColor=PRIMARY_NAVY, strokeWidth=1))
    # Booking -> Payment (1:N)
    d.add(Line(420, 150, 450, 150, strokeColor=PRIMARY_NAVY, strokeWidth=1))
    d.add(Line(450, 150, 450, 80, strokeColor=PRIMARY_NAVY, strokeWidth=1))

    return d

def create_er_diagram_restaurant():
    """Generates the drawing for the Restaurant & Orders ER Diagram."""
    d = Drawing(500, 160)
    
    def draw_entity(name, fields, x, y, width, height, pk_count=1):
        g = Group()
        g.add(Rect(x, y + height - 20, width, 20, fillColor=PRIMARY_NAVY, strokeColor=GOLD, strokeWidth=1, rx=3, ry=3))
        g.add(String(x + 8, y + height - 14, name, fontName="Helvetica-Bold", fontSize=9, fillColor=colors.white))
        g.add(Rect(x, y, width, height - 20, fillColor=LIGHT_NEUTRAL, strokeColor=BORDER_COLOR, strokeWidth=1, rx=3, ry=3))
        curr_y = y + height - 32
        for idx, field in enumerate(fields):
            is_pk = idx < pk_count
            font = "Helvetica-Bold" if is_pk else "Helvetica"
            color = GOLD if is_pk else DARK_NEUTRAL
            prefix = "🔑 " if is_pk else "   "
            g.add(String(x + 6, curr_y, f"{prefix}{field}", fontName=font, fontSize=7.5, fillColor=color))
            curr_y -= 11
        return g

    # User
    d.add(draw_entity("User", ["id (PK)", "username"], 20, 90, 80, 50))
    # RestaurantOrder
    d.add(draw_entity("RestaurantOrder", ["id (PK)", "order_id", "user_id (FK)", "room_id (FK)", "total", "status"], 140, 40, 120, 90))
    # OrderItem
    d.add(draw_entity("OrderItem", ["id (PK)", "order_id (FK)", "menu_item_id (FK)", "quantity", "price"], 300, 40, 120, 80))
    # RestaurantMenu
    d.add(draw_entity("RestaurantMenu", ["id (PK)", "name", "category", "price"], 440, 60, 100, 70))

    # Connections
    # User -> RestaurantOrder (1:N)
    d.add(Line(100, 115, 140, 115, strokeColor=PRIMARY_NAVY, strokeWidth=1))
    # RestaurantOrder -> OrderItem (1:N)
    d.add(Line(260, 80, 300, 80, strokeColor=PRIMARY_NAVY, strokeWidth=1))
    # RestaurantMenu -> OrderItem (1:N)
    d.add(Line(440, 95, 420, 95, strokeColor=PRIMARY_NAVY, strokeWidth=1))

    return d

def generate_pdf():
    pdf_filename = "db_er_diagram.pdf"
    doc = SimpleDocTemplate(
        pdf_filename,
        pagesize=letter,
        leftMargin=54,
        rightMargin=54,
        topMargin=54,
        bottomMargin=54
    )
    
    styles = getSampleStyleSheet()
    
    # Custom styles matching Exotic Hotel Branding
    title_style = ParagraphStyle(
        'CoverTitle',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=28,
        leading=34,
        textColor=PRIMARY_NAVY,
        alignment=1, # Center
        spaceAfter=15
    )
    
    subtitle_style = ParagraphStyle(
        'CoverSubtitle',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=13,
        leading=18,
        textColor=GOLD,
        alignment=1,
        spaceAfter=50
    )
    
    h1_style = ParagraphStyle(
        'Heading1_Custom',
        parent=styles['Heading1'],
        fontName='Helvetica-Bold',
        fontSize=18,
        leading=22,
        textColor=PRIMARY_NAVY,
        spaceBefore=20,
        spaceAfter=12,
        keepWithNext=True
    )

    h2_style = ParagraphStyle(
        'Heading2_Custom',
        parent=styles['Heading2'],
        fontName='Helvetica-Bold',
        fontSize=12,
        leading=16,
        textColor=GOLD,
        spaceBefore=14,
        spaceAfter=8,
        keepWithNext=True
    )
    
    body_style = ParagraphStyle(
        'Body_Custom',
        parent=styles['BodyText'],
        fontName='Helvetica',
        fontSize=9.5,
        leading=14,
        textColor=DARK_NEUTRAL,
        spaceAfter=10
    )

    table_header_style = ParagraphStyle(
        'TableHeader',
        parent=styles['Normal'],
        fontName='Helvetica-Bold',
        fontSize=8.5,
        textColor=colors.white
    )

    table_body_style = ParagraphStyle(
        'TableBody',
        parent=styles['Normal'],
        fontName='Helvetica',
        fontSize=8,
        textColor=DARK_NEUTRAL
    )

    story = []
    
    # =========================================================================
    # PAGE 1: COVER PAGE
    # =========================================================================
    story.append(Spacer(1, 120))
    story.append(Paragraph("HOTEL EXOTIC", subtitle_style))
    story.append(Paragraph("Database Architecture &<br/>Entity-Relationship Diagram", title_style))
    story.append(Spacer(1, 10))
    
    # Divider line
    divider = Drawing(500, 10)
    divider.add(Line(0, 5, 500, 5, strokeColor=GOLD, strokeWidth=2))
    story.append(divider)
    story.append(Spacer(1, 30))
    
    info_data = [
        [Paragraph("<b>Project Name:</b>", body_style), Paragraph("Hotel Exotic Management System (Ahmedabad)", body_style)],
        [Paragraph("<b>Framework:</b>", body_style), Paragraph("Django 6.0 LTS", body_style)],
        [Paragraph("<b>Database Engine:</b>", body_style), Paragraph("SQLite / PostgreSQL Ready (Django ORM)", body_style)],
        [Paragraph("<b>Total Seeding Models:</b>", body_style), Paragraph("20 Normalized Entities", body_style)],
        [Paragraph("<b>Generated On:</b>", body_style), Paragraph(timezone.now().strftime("%B %d, %Y"), body_style)]
    ]
    info_table = Table(info_data, colWidths=[150, 350])
    info_table.setStyle(TableStyle([
        ('VALIGN', (0,0), (-1,-1), 'TOP'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
    ]))
    story.append(info_table)
    
    story.append(Spacer(1, 100))
    story.append(Paragraph("<font color='#6B7280'>Designed and compiled for Exotic Hotel Naranpura, Ahmedabad.</font>", subtitle_style))
    story.append(PageBreak())
    
    # =========================================================================
    # PAGE 2: CORE BOOKING SYSTEM
    # =========================================================================
    story.append(Paragraph("1. Core Booking System Schema", h1_style))
    story.append(Paragraph(
        "The core booking schema coordinates room inventories, room categories, customer details, bookings, and billing invoices. "
        "The relationship between <i>RoomCategory</i> and <i>Room</i> is 1-to-Many. The <i>Booking</i> table serves as the junction entity "
        "linking <i>User</i>, <i>Room</i>, and billing information (<i>Payment</i> & <i>Invoice</i>).", body_style
    ))
    
    story.append(Spacer(1, 10))
    story.append(Paragraph("Core ER Diagram Representation:", h2_style))
    story.append(create_er_diagram_core())
    story.append(Spacer(1, 15))
    
    # Table dictionary for Core models
    story.append(Paragraph("Core System Data Dictionary Summary:", h2_style))
    core_table_data = [
        [Paragraph("Table Name", table_header_style), Paragraph("Primary Key", table_header_style), Paragraph("Foreign Keys / Connections", table_header_style), Paragraph("Key Purpose", table_header_style)],
        [Paragraph("User", table_body_style), Paragraph("id", table_body_style), Paragraph("None", table_body_style), Paragraph("Django default authentication model", table_body_style)],
        [Paragraph("CustomerProfile", table_body_style), Paragraph("id", table_body_style), Paragraph("user_id (User)", table_body_style), Paragraph("Stores custom profile fields, addresses & id proofs", table_body_style)],
        [Paragraph("RoomCategory", table_body_style), Paragraph("id", table_body_style), Paragraph("None", table_body_style), Paragraph("Defines types like Deluxe, Suite with base rates", table_body_style)],
        [Paragraph("Room", table_body_style), Paragraph("id", table_body_style), Paragraph("category_id (RoomCategory)", table_body_style), Paragraph("Tracks room stats, pricing, amenities, status", table_body_style)],
        [Paragraph("Booking", table_body_style), Paragraph("id", table_body_style), Paragraph("user_id, room_id", table_body_style), Paragraph("Links stays, dates, guests, subtotal, and coupons", table_body_style)],
        [Paragraph("Payment", table_body_style), Paragraph("id", table_body_style), Paragraph("booking_id (Booking)", table_body_style), Paragraph("Logs transactions, payment modes & status", table_body_style)]
    ]
    t1 = Table(core_table_data, colWidths=[100, 70, 150, 180])
    t1.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY_NAVY),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, LIGHT_NEUTRAL]),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t1)
    
    story.append(PageBreak())
    
    # =========================================================================
    # PAGE 3: RESTAURANT & ORDERING SCHEMA
    # =========================================================================
    story.append(Paragraph("2. Restaurant & Ordering System Schema", h1_style))
    story.append(Paragraph(
        "Hotel Exotic provides a high-end multi-cuisine restaurant service with options for standard tables and in-room dining delivery. "
        "The schema uses a normalized structure where a <i>RestaurantOrder</i> has a 1-to-Many connection with <i>OrderItem</i>, which "
        "references individual menu listings from the <i>RestaurantMenu</i> table.", body_style
    ))
    
    story.append(Spacer(1, 10))
    story.append(Paragraph("Restaurant System ER Diagram:", h2_style))
    story.append(create_er_diagram_restaurant())
    story.append(Spacer(1, 15))
    
    story.append(Paragraph("Restaurant Data Dictionary Summary:", h2_style))
    rest_table_data = [
        [Paragraph("Table Name", table_header_style), Paragraph("Primary Key", table_header_style), Paragraph("Foreign Keys", table_header_style), Paragraph("Description & Fields", table_header_style)],
        [Paragraph("RestaurantMenu", table_body_style), Paragraph("id", table_body_style), Paragraph("None", table_body_style), Paragraph("Contains food/beverage item details, prices & dietary flags", table_body_style)],
        [Paragraph("RestaurantOrder", table_body_style), Paragraph("id", table_body_style), Paragraph("user_id, room_id", table_body_style), Paragraph("Tracks order numbers, delivery destination, status, and costs", table_body_style)],
        [Paragraph("OrderItem", table_body_style), Paragraph("id", table_body_style), Paragraph("order_id, menu_item_id", table_body_style), Paragraph("Intersection details log for item quantity and captured price", table_body_style)]
    ]
    t2 = Table(rest_table_data, colWidths=[110, 70, 140, 180])
    t2.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY_NAVY),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, LIGHT_NEUTRAL]),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t2)
    
    story.append(PageBreak())
    
    # =========================================================================
    # PAGE 4: OPERATIONS & SUPPORT MODELS
    # =========================================================================
    story.append(Paragraph("3. Operations, Admin & Support Schema", h1_style))
    story.append(Paragraph(
        "To run the custom Admin Dashboard and keep users informed, the database utilizes several supporting, self-contained tables: "
        "<i>Staff</i> (tied 1-to-1 to <i>User</i>), <i>FAQ</i> for customer queries, <i>ContactMessage</i> for support, and "
        "<i>WebsiteSettings</i> as a singleton storage point for global branding configuration.", body_style
    ))
    
    story.append(Spacer(1, 10))
    story.append(Paragraph("Operational & Marketing Entities List:", h2_style))
    
    ops_table_data = [
        [Paragraph("Model Name", table_header_style), Paragraph("Key Fields", table_header_style), Paragraph("Purpose / Custom Admin Usage", table_header_style)],
        [Paragraph("Staff", table_body_style), Paragraph("employee_id, department, position, salary, shift", table_body_style), Paragraph("Keeps track of employee shifts, roles and salaries inside admin panel", table_body_style)],
        [Paragraph("Review", table_body_style), Paragraph("user, room, rating, title, comment, is_approved", table_body_style), Paragraph("Handles client reviews. Admin dashboard allows approval moderating", table_body_style)],
        [Paragraph("Notification", table_body_style), Paragraph("user, title, message, notification_type, is_read", table_body_style), Paragraph("Pushes automated alerts to the user portal on booking updates", table_body_style)],
        [Paragraph("Offer", table_body_style), Paragraph("code, title, discount_value, min_booking_amount", table_body_style), Paragraph("Validates promotional coupons applied at booking checkouts", table_body_style)],
        [Paragraph("ContactMessage", table_body_style), Paragraph("name, email, subject, message, is_read, replied", table_body_style), Paragraph("Caches questions entered by customers in the 'Contact' page form", table_body_style)],
        [Paragraph("WebsiteSettings", table_body_style), Paragraph("site_name, tagline, phone, email, address, check_in_time", table_body_style), Paragraph("Singleton class managing variables referenced everywhere globally", table_body_style)]
    ]
    t3 = Table(ops_table_data, colWidths=[110, 160, 230])
    t3.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), PRIMARY_NAVY),
        ('GRID', (0,0), (-1,-1), 0.5, BORDER_COLOR),
        ('ROWBACKGROUNDS', (0,1), (-1,-1), [colors.white, LIGHT_NEUTRAL]),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 5),
        ('TOPPADDING', (0,0), (-1,-1), 5),
    ]))
    story.append(t3)
    
    story.append(Spacer(1, 30))
    story.append(Paragraph("<b>Database Normalization Notes:</b>", h2_style))
    story.append(Paragraph(
        "• All relationships enforce referential integrity using <code>on_delete=models.CASCADE</code> or <code>models.SET_NULL</code>.<br/>"
        "• Standard indexes are generated on Slug fields and unique constraint indexes on Booking/Order ID strings to optimize lookup speed.<br/>"
        "• Ratings and pricing decimals are stored using precise Django <code>DecimalField</code> properties to avoid float math precision conflicts.", body_style
    ))
    
    doc.build(story, canvasmaker=NumberedCanvas)
    print("ER Diagram PDF generated successfully as: db_er_diagram.pdf")

if __name__ == "__main__":
    generate_pdf()
