# middleware.py
from django.utils.deprecation import MiddlewareMixin
from django.utils.timezone import now
from .models import ActionLog


class AdminActionLogMiddleware(MiddlewareMixin):
    def process_response(self, request, response):
        if request.user.is_authenticated and request.path.startswith("/admin/"):
            if hasattr(request, "admin_action"):
                ActionLog.objects.create(
                    user=request.user,
                    action_type=request.admin_action,
                    model_name=request.admin_model,
                    object_id=request.admin_object_id,
                    change_message=request.admin_change_message,
                    timestamp=now(),
                )
        return response
