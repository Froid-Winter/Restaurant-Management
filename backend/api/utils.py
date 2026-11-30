from datetime import datetime, time, timedelta

from django.utils import timezone
from django.utils.dateparse import parse_date, parse_datetime
from rest_framework.exceptions import ValidationError


def parse_query_datetime(value, param_name="date", end_of_day_for_date_only=False):
    """Parse an ISO date or datetime query parameter into a timezone-aware datetime.

    Raises ``rest_framework.exceptions.ValidationError`` on invalid input so API
    endpoints return HTTP 400 instead of crashing with HTTP 500.
    """
    dt = parse_datetime(value)
    if dt is not None:
        if timezone.is_naive(dt):
            return timezone.make_aware(dt, timezone.get_current_timezone())
        return dt

    d = parse_date(value)
    if d is not None:
        if end_of_day_for_date_only:
            d = d + timedelta(days=1)
        dt = datetime.combine(d, time.min)
        return timezone.make_aware(dt, timezone.get_current_timezone())

    raise ValidationError({param_name: f"Invalid date/datetime format: '{value}'. Use ISO format (YYYY-MM-DD or YYYY-MM-DDTHH:MM:SS)."})


def parse_date_range(request):
    """Parse optional ``start`` and ``end`` query parameters into ``(start_dt, end_dt)``.

    Defaults to the current local day ``[today 00:00, tomorrow 00:00)`` when omitted.
    """
    now = timezone.now()
    today_start = timezone.localtime(now).replace(hour=0, minute=0, second=0, microsecond=0)

    start_raw = request.query_params.get("start")
    end_raw = request.query_params.get("end")

    if start_raw:
        start = parse_query_datetime(start_raw, param_name="start")
    else:
        start = today_start

    if end_raw:
        end = parse_query_datetime(end_raw, param_name="end", end_of_day_for_date_only=True)
    else:
        end = start + timedelta(days=1)

    if end <= start:
        raise ValidationError({"end": "'end' must be after 'start'."})

    return start, end
