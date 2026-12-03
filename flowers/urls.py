from django.urls import path, include
from rest_framework.routers import DefaultRouter
from . import views, cbv_views
from .viewsets import CategoryViewSet, ColorViewSet, CareGuideViewSet, FlowerViewSet

app_name = 'flowers'

# Inicjalizujemy router i rejestrujemy nasze ViewSety (generuje trasy względne: categories/, flowers/...)
router = DefaultRouter()
router.register(r'categories', CategoryViewSet, basename='category')
router.register(r'colors', ColorViewSet, basename='color')
router.register(r'care-guides', CareGuideViewSet, basename='careguide')
router.register(r'flowers', FlowerViewSet, basename='flower')

urlpatterns = [
    # 1. Tradycyjne widoki HTML (MVT) z Lab 3
    path('', views.flower_list, name='flower-list'),
    path('kwiat/<slug:slug>/', views.flower_detail, name='flower-detail'),
    path('about/', views.about_view, name='flowers-about'),

    # 2. Statystyki (APIView)
    path('api/v1/summary/', cbv_views.CatalogSummaryAPIView.as_view(), name='api-summary'),

    # 3. Profesjonalne REST API oparte na ViewSets i Routerze osadzone pod prefiksem wersji v1
    path('api/v1/', include(router.urls)),
]