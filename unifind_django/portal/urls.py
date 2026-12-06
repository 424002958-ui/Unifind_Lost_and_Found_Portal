from django.contrib.auth.views import LogoutView
from django.urls import path

from . import api_views, views

urlpatterns = [
    path('', views.home, name='home'),
    path('register/', views.register, name='register'),
    path('login/', views.RoleLoginView.as_view(), name='login'),
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('logout/', LogoutView.as_view(), name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('items/new/', views.item_create, name='item_create'),
    path('items/<int:pk>/', views.item_detail, name='item_detail'),
    path('items/<int:pk>/edit/', views.item_edit, name='item_edit'),
    path('items/<int:pk>/delete/', views.item_delete, name='item_delete'),
    path('items/<int:pk>/resolve/', views.item_resolve, name='item_resolve'),
    path('claims/<int:pk>/<str:decision>/', views.claim_decision, name='claim_decision'),

    # API Endpoints for Tkinter Admin Dashboard
    path('api/admin/login/', api_views.api_admin_login, name='api_admin_login'),
    path('api/items/', api_views.api_items_list, name='api_items_list'),
    path('api/items/<int:pk>/', api_views.api_item_detail, name='api_item_detail'),
]