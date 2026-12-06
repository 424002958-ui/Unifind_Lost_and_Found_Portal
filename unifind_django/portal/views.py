from datetime import date

from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.decorators import login_required
from django.contrib.auth.views import LoginView
from django.core.paginator import Paginator
from django.db.models import Q
from django.http import HttpResponseForbidden
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from .forms import ClaimForm, ItemForm, RoleLoginForm, StudentPasswordResetForm, StudentRegisterForm
from .models import ClaimRequest, Item


@login_required
def home(request):
    tab = request.GET.get('tab', 'all')
    q = request.GET.get('q', '').strip()
    category = request.GET.get('category', '').strip()

    base_qs = Item.objects.select_related('posted_by')
    counts = {
        'all': base_qs.filter(status=Item.Status.OPEN).count(),
        'lost': base_qs.filter(status=Item.Status.OPEN, item_type=Item.ItemType.LOST).count(),
        'found': base_qs.filter(status=Item.Status.OPEN, item_type=Item.ItemType.FOUND).count(),
        'claimed': base_qs.filter(status=Item.Status.CLAIMED).count(),
    }

    items = base_qs
    if tab == 'lost':
        items = items.filter(status=Item.Status.OPEN, item_type=Item.ItemType.LOST)
    elif tab == 'found':
        items = items.filter(status=Item.Status.OPEN, item_type=Item.ItemType.FOUND)
    elif tab == 'claimed':
        items = items.filter(status=Item.Status.CLAIMED)
    else:
        tab = 'all'
        items = items.filter(status=Item.Status.OPEN)

    if q:
        items = items.filter(Q(title__icontains=q) | Q(description__icontains=q) | Q(location__icontains=q))
    if category:
        items = items.filter(category=category)

    paginator = Paginator(items, 9)
    page_obj = paginator.get_page(request.GET.get('page'))

    params = request.GET.copy()
    params.pop('page', None)

    return render(request, 'home.html', {
        'page_obj': page_obj,
        'tab': tab,
        'q': q,
        'category': category,
        'categories': Item.Category.choices,
        'counts': counts,
        'querystring': params.urlencode(),
    })


def register(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = StudentRegisterForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        login(request, user)
        messages.success(request, 'Account created! Welcome to UniFind.')
        return redirect('home')
    return render(request, 'register.html', {'form': form})


class RoleLoginView(LoginView):
    template_name = 'login.html'
    authentication_form = RoleLoginForm
    redirect_authenticated_user = True

    def get_success_url(self):
        next_url = self.get_redirect_url()
        if next_url:
            return next_url
        if self.request.POST.get('role') == 'admin' and self.request.user.is_staff:
            return '/admin/'
        return super().get_success_url()


def forgot_password(request):
    if request.user.is_authenticated:
        return redirect('home')
    form = StudentPasswordResetForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        form.save()
        messages.success(request, 'Password updated! You can now log in with your new password.')
        return redirect('login')
    return render(request, 'forgot_password.html', {'form': form})


@login_required
def dashboard(request):
    my_items = Item.objects.filter(posted_by=request.user).prefetch_related('claims__claimant__profile')
    incoming_claims = ClaimRequest.objects.filter(item__posted_by=request.user).select_related('item', 'claimant', 'claimant__profile')
    pending_incoming = incoming_claims.filter(status=ClaimRequest.Status.PENDING)
    reviewed_incoming = incoming_claims.exclude(status=ClaimRequest.Status.PENDING)[:8]
    my_claims = ClaimRequest.objects.filter(claimant=request.user).select_related('item', 'item__posted_by', 'item__posted_by__profile')

    open_count = my_items.filter(status=Item.Status.OPEN).count()
    reunited_count = (
        Item.objects.filter(
            Q(posted_by=request.user, status=Item.Status.CLAIMED)
            | Q(claims__claimant=request.user, claims__status=ClaimRequest.Status.APPROVED)
        )
        .distinct()
        .count()
    )

    return render(request, 'dashboard.html', {
        'today': date.today(),
        'my_items': my_items,
        'pending_incoming': pending_incoming,
        'reviewed_incoming': reviewed_incoming,
        'my_claims': my_claims,
        'open_count': open_count,
        'reunited_count': reunited_count,
    })


@login_required
def item_create(request):
    form = ItemForm(request.POST or None, request.FILES or None)
    if request.method == 'POST' and form.is_valid():
        item = form.save(commit=False)
        item.posted_by = request.user
        if not getattr(item, 'date_occurred', None):
            item.date_occurred = date.today()
        item.save()
        messages.success(request, 'Your post is now live.')
        return redirect(item.get_absolute_url())
    return render(request, 'item_form.html', {'form': form, 'is_edit': False})


@login_required
def item_detail(request, pk):
    item = get_object_or_404(Item.objects.select_related('posted_by', 'posted_by__profile'), pk=pk)
    is_owner = request.user.is_authenticated and item.posted_by_id == request.user.id
    user_claim = None
    claims = None
    claim_form = None

    if is_owner:
        claims = item.claims.select_related('claimant', 'claimant__profile')
    elif request.user.is_authenticated:
        user_claim = ClaimRequest.objects.filter(item=item, claimant=request.user).first()
        if item.is_open and user_claim is None:
            if request.method == 'POST':
                claim_form = ClaimForm(request.POST, item=item)
                if claim_form.is_valid():
                    claim = claim_form.save(commit=False)
                    claim.item = item
                    claim.claimant = request.user
                    claim.save()
                    if item.item_type == Item.ItemType.LOST:
                        messages.success(request, 'Found report sent to the owner!')
                    else:
                        messages.success(request, 'Claim request sent to the finder!')
                    return redirect(item.get_absolute_url())
            else:
                claim_form = ClaimForm(item=item)

    poster_profile = getattr(item.posted_by, 'profile', None)
    poster_contact = poster_profile.contact if poster_profile else item.posted_by.email

    return render(request, 'item_detail.html', {
        'item': item,
        'is_owner': is_owner,
        'user_claim': user_claim,
        'claims': claims,
        'claim_form': claim_form,
        'poster_contact': poster_contact,
    })


@login_required
def item_edit(request, pk):
    item = get_object_or_404(Item, pk=pk)
    if item.posted_by != request.user and not request.user.is_staff:
        return HttpResponseForbidden('Not allowed.')
    form = ItemForm(request.POST or None, request.FILES or None, instance=item)
    if request.method == 'POST' and form.is_valid():
        updated_item = form.save(commit=False)
        if not getattr(updated_item, 'date_occurred', None):
            updated_item.date_occurred = date.today()
        updated_item.save()
        messages.success(request, 'Post updated.')
        return redirect(item.get_absolute_url())
    return render(request, 'item_form.html', {'form': form, 'item': item, 'is_edit': True})


@login_required
@require_POST
def item_delete(request, pk):
    item = get_object_or_404(Item, pk=pk)
    if item.posted_by != request.user and not request.user.is_staff:
        return HttpResponseForbidden('Not allowed.')
    item.delete()
    messages.success(request, 'Post deleted.')
    return redirect('dashboard')


@login_required
@require_POST
def item_resolve(request, pk):
    item = get_object_or_404(Item, pk=pk)
    if item.posted_by != request.user and not request.user.is_staff:
        return HttpResponseForbidden('Not allowed.')
    item.status = Item.Status.CLAIMED
    item.save(update_fields=['status'])
    messages.success(request, 'Item marked as reunited.')
    return redirect(item.get_absolute_url())


@login_required
@require_POST
def claim_decision(request, pk, decision):
    claim = get_object_or_404(ClaimRequest.objects.select_related('item'), pk=pk)
    item = claim.item
    if item.posted_by != request.user and not request.user.is_staff:
        return HttpResponseForbidden('Not allowed.')

    if decision == 'approve':
        claim.status = ClaimRequest.Status.APPROVED
        claim.save(update_fields=['status'])
        item.claims.filter(status=ClaimRequest.Status.PENDING).exclude(pk=claim.pk).update(status=ClaimRequest.Status.REJECTED)
        item.status = Item.Status.CLAIMED
        item.save(update_fields=['status'])
        messages.success(request, 'Approved! Your contact info is now shared with them.')
    elif decision == 'reject':
        claim.status = ClaimRequest.Status.REJECTED
        claim.save(update_fields=['status'])
        messages.info(request, 'Request declined.')

    next_url = request.POST.get('next')
    return redirect(next_url or item.get_absolute_url())