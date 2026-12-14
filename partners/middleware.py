from django.contrib.auth.models import User
from .models import LoginLog


class AdminLoginLogMiddleware:
    """Middleware для логирования входов в административную панель"""

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        response = self.get_response(request)

        # Логируем успешные входы в админку
        if (request.path.startswith('/admin/')
                and request.user.is_authenticated
                and hasattr(request, 'session')
                and '_auth_user_id' in request.session):

            # Проверяем, не логируем ли мы уже этот вход
            user = request.user
            if not LoginLog.objects.filter(
                user=user,
                login_time__date=request.session.get('_login_logged_date')
            ).exists():
                LoginLog.objects.create(
                    user=user,
                    ip_address=request.META.get('REMOTE_ADDR'),
                    success=True
                )
                request.session['_login_logged_date'] = str(
                    __import__('datetime').date.today()
                )

        return response