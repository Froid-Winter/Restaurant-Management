import threading

_thread_locals = threading.local()


def get_current_user():
    """Return the authenticated user for the current request, if any."""
    user = getattr(_thread_locals, 'user', None)
    if user is not None:
        return user
    request = getattr(_thread_locals, 'request', None)
    if request is not None:
        return getattr(request, 'user', None)
    return None


class AuditMiddleware:
    """Attach the active request to thread-local storage for signal handlers.

    Storing the request object (rather than reading ``request.user`` up front)
    ensures DRF's JWTAuthentication user is visible to signals fired inside views.
    """

    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        _thread_locals.request = request
        try:
            return self.get_response(request)
        finally:
            _thread_locals.request = None
            _thread_locals.user = None
