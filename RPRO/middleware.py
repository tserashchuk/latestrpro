"""HTTP Basic Auth gate for private demo deploys."""

import base64
import secrets

from django.conf import settings
from django.http import HttpResponse


class BasicAuthMiddleware:
    """Ask for login/password when BASIC_AUTH_USER and BASIC_AUTH_PASSWORD are set."""

    def __init__(self, get_response):
        self.get_response = get_response
        self.username = getattr(settings, 'BASIC_AUTH_USER', '') or ''
        self.password = getattr(settings, 'BASIC_AUTH_PASSWORD', '') or ''
        self.enabled = bool(self.username and self.password)
        self.realm = getattr(settings, 'BASIC_AUTH_REALM', 'EcoSkup demo')

    def __call__(self, request):
        if not self.enabled or self._authorized(request):
            return self.get_response(request)
        response = HttpResponse(
            'Требуется авторизация для демо-сайта.',
            status=401,
            content_type='text/plain; charset=utf-8',
        )
        response['WWW-Authenticate'] = f'Basic realm="{self.realm}"'
        response['Cache-Control'] = 'no-store'
        response['X-Robots-Tag'] = 'noindex, nofollow'
        return response

    def _authorized(self, request):
        header = request.META.get('HTTP_AUTHORIZATION', '')
        if not header.startswith('Basic '):
            return False
        try:
            decoded = base64.b64decode(header[6:]).decode('utf-8')
        except (ValueError, UnicodeDecodeError):
            return False
        if ':' not in decoded:
            return False
        user, password = decoded.split(':', 1)
        return (
            secrets.compare_digest(user, self.username)
            and secrets.compare_digest(password, self.password)
        )
