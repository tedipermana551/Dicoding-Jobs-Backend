from rest_framework.response import Response


def success_response(data=None, message="Success", status_code=200):
    """
    Standard success envelope for non-paginated responses (retrieve, create,
    update, delete) so every endpoint in the API shares the same shape:

        {
            "success": true,
            "message": "...",
            "data": {...} | [...] | null
        }
    """
    return Response(
        {
            "success": True,
            "message": message,
            "data": data,
        },
        status=status_code,
    )
