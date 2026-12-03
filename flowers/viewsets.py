from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticatedOrReadOnly, IsAuthenticated
from .models import Category, Color, Flower, CareGuide
from .serializers import (
    CategorySerializer, ColorSerializer, CareGuideSerializer,
    FlowerModelSerializer, FlowerListSerializer
)


class CategoryViewSet(viewsets.ModelViewSet):
    """
    Kompletny zestaw operacji CRUD dla kategorii kwiatów.
    """
    queryset = Category.objects.prefetch_related('flowers').all()
    serializer_class = CategorySerializer

    def destroy(self, request, *args, **kwargs):
        """Blokada usunięcia kategorii, która posiada przypisane kwiaty."""
        category = self.get_object()
        if category.flowers.exists():
            return Response(
                {"error": "Nie można usunąć kategorii, do której są przypisane kwiaty."},
                status=status.HTTP_400_BAD_REQUEST
            )
        return super().destroy(request, *args, **kwargs)

    # Niestandardowa akcja dla konkretnej kategorii: GET /flowers/api/v1/categories/{id}/flowers/
    @action(detail=True, methods=['get'])
    def flowers(self, request, pk=None):
        """Zwraca dostępne kwiaty przypisane do danej kategorii."""
        category = self.get_object()
        flowers = category.flowers.filter(is_available=True).select_related('category').prefetch_related('colors')
        serializer = FlowerListSerializer(flowers, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)


class ColorViewSet(viewsets.ModelViewSet):
    # CRUD kolorów
    queryset = Color.objects.all()
    serializer_class = ColorSerializer


class CareGuideViewSet(viewsets.ModelViewSet):
    # CRUD porad
    queryset = CareGuide.objects.select_related('flower').all()
    serializer_class = CareGuideSerializer


class FlowerViewSet(viewsets.ModelViewSet):
    """
    Kompletny zestaw operacji CRUD dla kwiatów z dynamicznym wyborem serializatora
    oraz niestandardowymi akcjami biznesowymi.
    """
    queryset = Flower.objects.select_related('category', 'added_by', 'care_guide').prefetch_related('colors').all()
    permission_classes = [IsAuthenticatedOrReadOnly]

    def get_serializer_class(self):
        """
        Dla listy kwiatów oraz akcji zwracających kolekcje używamy lżejszego FlowerListSerializer.
        Dla szczegółów (retrieve) oraz zapisu (create, update, partial_update) używamy FlowerModelSerializer.
        """
        if self.action in ['list', 'recommended', 'my_flowers']:
            return FlowerListSerializer
        return FlowerModelSerializer

    # Niestandardowa akcja dla kolekcji: GET /flowers/api/v1/flowers/recommended/?light=cien
    @action(detail=False, methods=['get'])
    def recommended(self, request):
        """Kwiaty dobrane do nasłonecznienia."""
        light = request.query_params.get('light')
        if light not in ['slonce', 'polcien', 'cien']:
            return Response(
                {"error": "Podaj parametr light: slonce, polcien lub cien."},
                status=status.HTTP_400_BAD_REQUEST
            )

        flowers = self.get_queryset().filter(is_available=True, care_guide__light=light)

        # tylko bezpieczne dla zwierząt
        if request.query_params.get('pet_safe', '').lower() == 'true':
            flowers = flowers.filter(care_guide__is_pet_safe=True)

        serializer = self.get_serializer(flowers, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    # Niestandardowa akcja dla pojedynczego obiektu: POST /flowers/api/v1/flowers/{id}/toggle_available/
    @action(detail=True, methods=['post'])
    def toggle_available(self, request, pk=None):
        """Przełącza dostępność kwiatu (is_available)."""
        flower = self.get_object()

        # cena 0 blokuje udostępnienie
        if not flower.is_available and flower.price <= 0:
            return Response(
                {"error": "Nie można udostępnić kwiatu z ceną 0.00 PLN."},
                status=status.HTTP_400_BAD_REQUEST
            )

        flower.is_available = not flower.is_available
        flower.save(update_fields=['is_available', 'updated_at'])
        status_text = "dostępny" if flower.is_available else "niedostępny"
        return Response({
            "message": f"Kwiat '{flower.name}' jest teraz {status_text}.",
            "is_available": flower.is_available
        }, status=status.HTTP_200_OK)

    def perform_create(self, serializer):
        """Automatyczne powiązanie tworzonego kwiatu z zalogowanym użytkownikiem."""
        serializer.save(added_by=self.request.user)

    # kwiaty dodane przez zalogowanego: GET /flowers/api/v1/flowers/my_flowers/
    @action(detail=False, methods=['get'], permission_classes=[IsAuthenticated])
    def my_flowers(self, request):
        flowers = self.get_queryset().filter(added_by=request.user).order_by('-created_at')

        # ?is_available=false -> tylko niedostępne
        is_available = request.query_params.get('is_available')
        if is_available is not None:
            flowers = flowers.filter(is_available=is_available.lower() == 'true')

        serializer = self.get_serializer(flowers, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)