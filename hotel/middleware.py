"""
Hotel Management System — Middleware
=====================================
Custom middleware for admin access control and AJAX error handling.
"""

from django.shortcuts import redirect
from django.http import JsonResponse


class AdminAccessMiddleware:
    """
    Restrict access to admin dashboard routes.
    Only staff users and superusers can access /admin-dashboard/ URLs.
    """
    
    def __init__(self, get_response):
        self.get_response = get_response
    
    def __call__(self, request):
        # Check if the request is for an admin dashboard route
        if request.path.startswith('/admin-dashboard/'):
            if not request.user.is_authenticated:
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': False, 'message': 'Authentication required.'}, status=401)
                return redirect(f'/login/?next={request.path}')
            
            if not (request.user.is_staff or request.user.is_superuser):
                if request.headers.get('X-Requested-With') == 'XMLHttpRequest':
                    return JsonResponse({'success': False, 'message': 'Access denied.'}, status=403)
                return redirect('/')
        
        response = self.get_response(request)
        return response
