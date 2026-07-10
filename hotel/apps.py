from django.apps import AppConfig


class HotelConfig(AppConfig):
    """Configuration for the Hotel application."""
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'hotel'
    verbose_name = 'Hotel Management'
