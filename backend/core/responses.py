from rest_framework.renderers import JSONRenderer

class CustomJSONRenderer(JSONRenderer):
    """
    Standardize the JSON response format.
    Success:
    {
        "success": True,
        "message": "...",
        "data": {}
    }
    """
    def render(self, data, accepted_media_type=None, renderer_context=None):
        status_code = renderer_context['response'].status_code if renderer_context else 200
        
        # If the response is already formatted correctly (e.g., by exception handler)
        if isinstance(data, dict) and "success" in data:
            return super().render(data, accepted_media_type, renderer_context)

        # Standardize success response
        if status_code < 400:
            formatted_data = {
                "success": True,
                "message": data.pop("message", "Success") if isinstance(data, dict) and "message" in data else "Success",
                "data": data
            }
        else:
            # Handle unexpected errors that didn't go through exception handler
            formatted_data = {
                "success": False,
                "message": "Error occurred",
                "errors": data
            }

        return super().render(formatted_data, accepted_media_type, renderer_context)

def success_response(data=None, message="Success"):
    return {
        "success": True,
        "message": message,
        "data": data or {}
    }

def error_response(errors=None, message="Error"):
    return {
        "success": False,
        "message": message,
        "errors": errors or {}
    }
