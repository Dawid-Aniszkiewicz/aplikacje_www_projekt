from django.urls import path
from . import views, api_views

app_name = 'flowers'

urlpatterns = [
    # Widoki HTML (MVT)
    path('', views.flower_list, name='flower-list'),
    path('kwiat/<slug:slug>/', views.flower_detail, name='flower-detail'),
    path('about/', views.about_view, name='flowers-about'),

    # Endpointy REST API (DRF - Widoki funkcyjne)
    path('api/flowers/', api_views.flower_list_create_api, name='api-flower-list-create'),
    path('api/flowers/<int:pk>/', api_views.flower_detail_api, name='api-flower-detail'),
    path('api/categories/', api_views.category_list_api, name='api-category-list'),
    path('api/categories/<int:pk>/', api_views.category_detail_api, name='api-category-detail'),
]