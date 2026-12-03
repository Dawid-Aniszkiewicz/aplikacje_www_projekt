from django.contrib.auth.models import User
from django.db.models import Avg, Count, Max, Min, Q
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status, generics
from rest_framework.permissions import AllowAny, IsAuthenticated
from .models import Category, Color, Flower, CareGuide
from .serializers import UserRegistrationSerializer, CurrentUserSerializer


class CatalogSummaryAPIView(APIView):
    """Statystyki katalogu."""
    def get(self, request):
        available = Flower.objects.filter(is_available=True)

        # ceny
        prices = available.aggregate(
            average=Avg('price'),
            cheapest=Min('price'),
            most_expensive=Max('price'),
        )

        # kwiaty w kategoriach
        categories = Category.objects.annotate(
            available_flowers=Count('flowers', filter=Q(flowers__is_available=True))
        ).order_by('-available_flowers')

        return Response({
            "total_flowers": Flower.objects.count(),
            "available_flowers": available.count(),
            "categories_count": Category.objects.count(),
            "colors_count": Color.objects.count(),
            "pet_safe_flowers": CareGuide.objects.filter(is_pet_safe=True).count(),
            "average_price": round(prices['average'] or 0, 2),
            "cheapest_price": prices['cheapest'] or 0,
            "most_expensive_price": prices['most_expensive'] or 0,
            "flowers_per_category": [
                {"category": c.name, "available_flowers": c.available_flowers} for c in categories
            ],
        }, status=status.HTTP_200_OK)


class UserRegisterView(generics.CreateAPIView):
    """Publiczny endpoint rejestracji nowych użytkowników."""
    queryset = User.objects.all()
    serializer_class = UserRegistrationSerializer
    permission_classes = [AllowAny]


class CurrentUserProfileView(generics.RetrieveUpdateAPIView):
    # profil zalogowanego: GET / PUT / PATCH /flowers/api/me/
    serializer_class = CurrentUserSerializer
    permission_classes = [IsAuthenticated]

    def get_object(self):
        return self.request.user