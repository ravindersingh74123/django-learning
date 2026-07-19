from rest_framework.views import exception_handler
from rest_framework.exceptions import APIException
from django.core.exceptions import ValidationError as DjangoValidationError
from django.utils.translation import gettext_lazy as _

class CustomAPIException(APIException):
    status_code = 400
    default_detail = _('A server error occurred.')
    default_code = 'error'

def custom_exception_handler(exc, context):
    """
    Standardize exception responses.
    Failure:
    {
        "success": False,
        "message": "...",
        "errors": {}
    }
    """
    response = exception_handler(exc, context)

    if response is not None:
        errors = response.data
        message = "An error occurred"
        if isinstance(errors, list):
            errors = {"detail": errors}
            message = "Validation Error"
        elif isinstance(errors, dict) and "detail" in errors:
            message = errors.pop("detail")
            if not errors:
                errors = {"detail": message}
        else:
            message = "Validation Error"

        response.data = {
            "success": False,
            "message": str(message),
            "errors": errors
        }
    else:
        # Unhandled Django or standard Python exceptions
        if isinstance(exc, DjangoValidationError):
            return _handle_django_validation_error(exc)
        
        # Log unexpected error here in production
        data = {
            "success": False,
            "message": str(exc) if hasattr(exc, '__str__') else "An unexpected error occurred.",
            "errors": {}
        }
        from rest_framework.response import Response
        response = Response(data, status=500)

    return response

def _handle_django_validation_error(exc):
    from rest_framework.response import Response
    errors = exc.message_dict if hasattr(exc, 'message_dict') else {"detail": exc.messages}
    data = {
        "success": False,
        "message": "Validation Error",
        "errors": errors
    }
    return Response(data, status=400)
