import json
from django.contrib.auth import authenticate
from django.http import JsonResponse
from django.shortcuts import get_object_or_404
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods
from .models import Item


def _format_item(item):
    # Map Django Item statuses to the labels expected by Tkinter
    status_map = {
        "OPEN": "Pending",
        "CLAIMED": "Claimed",
    }
    raw_status = getattr(item, "status", "OPEN")
    display_status = status_map.get(raw_status.upper(), raw_status.title())

    poster_profile = getattr(item.posted_by, "profile", None) if item.posted_by else None
    contact = (
        getattr(poster_profile, "contact", None)
        or (item.posted_by.email if item.posted_by else "Not provided")
    )

    return {
        "id": item.id,
        "type": item.get_item_type_display() if hasattr(item, "get_item_type_display") else getattr(item, "item_type", "Item"),
        "title": item.title,
        "location": getattr(item, "location", "N/A"),
        "status": display_status,
        "description": getattr(item, "description", ""),
        "contact": contact,
    }


@csrf_exempt
@require_http_methods(["POST"])
def api_admin_login(request):
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    user = authenticate(
        username=data.get("username"),
        password=data.get("password"),
    )
    if user is not None and user.is_staff:
        return JsonResponse({"token": f"unifind-admin-{user.id}", "username": user.username})
    return JsonResponse({"error": "Invalid admin credentials"}, status=401)


@require_http_methods(["GET"])
def api_items_list(request):
    items = Item.objects.select_related("posted_by").order_by("-id")
    return JsonResponse([_format_item(item) for item in items], safe=False)


@csrf_exempt
@require_http_methods(["PATCH", "DELETE"])
def api_item_detail(request, pk):
    item = get_object_or_404(Item, pk=pk)

    if request.method == "DELETE":
        item.delete()
        return JsonResponse({"deleted": True})

    # Handle PATCH status updates from Tkinter buttons
    try:
        data = json.loads(request.body)
    except json.JSONDecodeError:
        return JsonResponse({"error": "Invalid JSON"}, status=400)

    new_status = data.get("status")
    if new_status:
        # Map Tkinter's status labels back to your Django Item model choices
        reverse_map = {
            "Pending": getattr(Item.Status, "OPEN", "OPEN"),
            "Approved": getattr(Item.Status, "OPEN", "OPEN"),
            "Claimed": getattr(Item.Status, "CLAIMED", "CLAIMED"),
            "Rejected": getattr(Item.Status, "REJECTED", "CLAIMED"),
        }
        item.status = reverse_map.get(new_status, new_status)
        item.save(update_fields=["status"])

    return JsonResponse(_format_item(item))