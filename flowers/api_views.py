from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from django.shortcuts import get_object_or_404
from .models import Flower, Category
from .serializers import FlowerModelSerializer, CategorySerializer


@api_view(['GET', 'POST'])
def flower_list_create_api(request):
    """
    GET: Zwraca listę kwiatów (opcjonalnie przefiltrowanych po kategorii lub kolorze).
    POST: Tworzy nowy kwiat po przejściu walidacji.
    """
    if request.method == 'GET':
        flowers = Flower.objects.select_related('category', 'added_by', 'care_guide').prefetch_related('colors').all()

        category_id = request.query_params.get('category')
        if category_id:
            flowers = flowers.filter(category_id=category_id)

        color_slug = request.query_params.get('color')
        if color_slug:
            flowers = flowers.filter(colors__slug=color_slug)

        serializer = FlowerModelSerializer(flowers, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        serializer = FlowerModelSerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def flower_detail_api(request, pk):
    """
    GET: Szczegóły pojedynczego kwiatu.
    PUT: Pełna aktualizacja kwiatu (wymaga wszystkich pól wymaganych).
    PATCH: Częściowa aktualizacja wybranych pól kwiatu (partial=True).
    DELETE: Usunięcie kwiatu.
    """
    queryset = Flower.objects.select_related('category', 'added_by', 'care_guide').prefetch_related('colors')
    flower = get_object_or_404(queryset, pk=pk)

    if request.method == 'GET':
        serializer = FlowerModelSerializer(flower)
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'PUT':
        serializer = FlowerModelSerializer(flower, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'PATCH':
        serializer = FlowerModelSerializer(flower, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        flower.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)


@api_view(['GET', 'POST'])
def category_list_api(request):
    """
    GET: Zwraca listę wszystkich kategorii z liczbą powiązanych kwiatów.
    POST: Tworzy nową kategorię.
    """
    if request.method == 'GET':
        categories = Category.objects.prefetch_related('flowers').all()
        serializer = CategorySerializer(categories, many=True)
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'POST':
        serializer = CategorySerializer(data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_201_CREATED)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)


@api_view(['GET', 'PUT', 'PATCH', 'DELETE'])
def category_detail_api(request, pk):
    """
    GET: Szczegóły kategorii.
    PUT / PATCH: Aktualizacja kategorii.
    DELETE: Usunięcie kategorii (tylko jeśli nie ma przypisanych kwiatów).
    """
    category = get_object_or_404(Category, pk=pk)

    if request.method == 'GET':
        serializer = CategorySerializer(category)
        return Response(serializer.data, status=status.HTTP_200_OK)

    elif request.method == 'PUT':
        serializer = CategorySerializer(category, data=request.data)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'PATCH':
        serializer = CategorySerializer(category, data=request.data, partial=True)
        if serializer.is_valid():
            serializer.save()
            return Response(serializer.data, status=status.HTTP_200_OK)
        return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

    elif request.method == 'DELETE':
        if category.flowers.exists():
            return Response(
                {"error": "Nie można usunąć kategorii, do której są przypisane kwiaty."},
                status=status.HTTP_400_BAD_REQUEST
            )
        category.delete()
        return Response(status=status.HTTP_204_NO_CONTENT)