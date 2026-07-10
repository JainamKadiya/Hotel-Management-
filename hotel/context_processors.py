"""
Hotel Management System — Context Processors
==============================================
Global template context variables available in all templates.
"""

from .models import WebsiteSettings, Notification


def site_settings(request):
    """Inject website settings into all templates."""
    try:
        settings = WebsiteSettings.load()
    except Exception:
        settings = None
    return {'site_settings': settings}


def notification_count(request):
    """Inject unread notification count for authenticated users."""
    if request.user.is_authenticated:
        count = Notification.objects.filter(user=request.user, is_read=False).count()
        return {'unread_notifications': count}
    return {'unread_notifications': 0}
