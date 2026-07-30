import logging

from django.core.exceptions import ObjectDoesNotExist
from django.http import Http404
from rest_framework import status
from rest_framework.exceptions import APIException
from rest_framework.response import Response
from rest_framework.views import exception_handler

logger = logging.getLogger(__name__)


def _flatten_errors(detail):
    """
    Normalize DRF's (sometimes nested) error `detail` structure into a flat
    list of human-readable error messages.
    """
    messages = []

    if isinstance(detail, dict):
        for field, value in detail.items():
            if isinstance(value, (list, tuple)):
                for item in value:
                    messages.append(f"{field}: {item}")
            else:
                messages.append(f"{field}: {value}")
    elif isinstance(detail, (list, tuple)):
        messages.extend(str(item) for item in detail)
    else:
        messages.append(str(detail))

    return messages


def custom_exception_handler(exc, context):
    """
    Wraps every DRF-raised exception (validation errors, 404s, permission
    errors, throttling, etc.) into one consistent JSON error envelope:

        {
            "success": false,
            "message": "<summary>",
            "errors": ["<detail>", ...]
        }

    Unhandled, non-DRF exceptions (e.g. unexpected server errors) are also
    caught here and turned into a safe 500 response instead of leaking a
    stack trace to the client.
    """
    response = exception_handler(exc, context)

    if response is not None:
        response.data = {
            "success": False,
            "message": "Request could not be processed",
            "errors": _flatten_errors(response.data),
        }
        return response

    # Exceptions DRF doesn't natively translate into a Response (e.g. Django's
    # ObjectDoesNotExist bubbling up from a queryset lookup, or Http404).
    if isinstance(exc, (Http404, ObjectDoesNotExist)):
        return Response(
            {
                "success": False,
                "message": "Resource not found",
                "errors": [str(exc) or "The requested resource does not exist."],
            },
            status=status.HTTP_404_NOT_FOUND,
        )

    # Anything else is a genuine, unexpected server error. Log it for
    # debugging and return a generic, safe payload to the client.
    logger.exception("Unhandled exception in API view", exc_info=exc)
    return Response(
        {
            "success": False,
            "message": "An unexpected error occurred. Please try again later.",
            "errors": [str(exc)] if isinstance(exc, APIException) else [],
        },
        status=status.HTTP_500_INTERNAL_SERVER_ERROR,
    )
