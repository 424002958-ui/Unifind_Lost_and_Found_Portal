from django.contrib import admin
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.utils.html import format_html

from .models import ClaimRequest, Item, StudentProfile

User = get_user_model()

admin.site.enable_nav_sidebar = False


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ('student_id', 'user', 'contact')
    search_fields = ('student_id', 'user__username', 'user__first_name', 'user__last_name')


@admin.register(Item)
class ItemAdmin(admin.ModelAdmin):
    list_display = ('title', 'item_type_badge', 'category', 'status_badge', 'location', 'posted_by', 'created_at')
    list_filter = ('item_type', 'status', 'category')
    search_fields = ('title', 'location', 'description', 'posted_by__username')

    def has_add_permission(self, request):
        return False

    @admin.display(description='Item Type', ordering='item_type')
    def item_type_badge(self, obj):
        css = 'uf-pill-red' if obj.item_type == Item.ItemType.LOST else 'uf-pill-green'
        return format_html('<span class="uf-pill {}">{}</span>', css, obj.get_item_type_display())

    @admin.display(description='Status', ordering='status')
    def status_badge(self, obj):
        if obj.status == Item.Status.CLAIMED:
            return format_html('<span class="uf-pill {}">{}</span>', 'uf-pill-green', 'Claimed')
        return format_html('<span class="uf-pill {}">{}</span>', 'uf-pill-amber', 'Open')


@admin.register(ClaimRequest)
class ClaimRequestAdmin(admin.ModelAdmin):
    list_display = ('item', 'claimant', 'claim_status_badge', 'submitted_at')
    list_filter = ('status',)
    search_fields = ('item__title', 'claimant__username', 'verification_answer')

    def has_add_permission(self, request):
        return False

    @admin.display(description='Status', ordering='status')
    def claim_status_badge(self, obj):
        mapping = {
            ClaimRequest.Status.APPROVED: 'uf-pill-green',
            ClaimRequest.Status.REJECTED: 'uf-pill-red',
            ClaimRequest.Status.PENDING: 'uf-pill-amber',
        }
        css = mapping.get(obj.status, 'uf-pill-slate')
        return format_html('<span class="uf-pill {}">{}</span>', css, obj.get_status_display())


_default_each_context = admin.site.each_context


def unifind_admin_context(request):
    context = _default_each_context(request)
    if request.path == '/admin/':
        context.update({
            'lost_count': Item.objects.filter(status=Item.Status.OPEN, item_type=Item.ItemType.LOST).count(),
            'found_count': Item.objects.filter(status=Item.Status.OPEN, item_type=Item.ItemType.FOUND).count(),
            'pending_count': ClaimRequest.objects.filter(status=ClaimRequest.Status.PENDING).count(),
            'reunited_count': Item.objects.filter(status=Item.Status.CLAIMED).count(),
            'student_count': StudentProfile.objects.count(),
            'open_items_count': Item.objects.filter(status=Item.Status.OPEN).count(),
            'total_items_count': Item.objects.count(),
            'total_claims_count': ClaimRequest.objects.count(),
            'user_count': User.objects.count(),
            'group_count': Group.objects.count(),
            'latest_items': Item.objects.select_related('posted_by').order_by('-created_at')[:6],
            'pending_claims': ClaimRequest.objects.filter(status=ClaimRequest.Status.PENDING)
            .select_related('item', 'claimant')[:6],
        })
    return context


admin.site.each_context = unifind_admin_context