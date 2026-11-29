from rest_framework import serializers
from .models import Flower, Category
from django.contrib.auth.models import User


class FlowerSerializer(serializers.Serializer):
    """
    Niskopoziomowy serializator modelu Flower dziedziczący po serializers.Serializer.
    Wszystkie pola oraz operacje zapisu definiujemy jawnie.
    """
    id = serializers.IntegerField(read_only=True)
    name = serializers.CharField(required=True, max_length=100)
    latin_name = serializers.CharField(max_length=150, required=False, allow_blank=True)
    slug = serializers.SlugField(required=True, max_length=120)
    category_id = serializers.PrimaryKeyRelatedField(
        queryset=Category.objects.all(),
        source='category',
        write_only=False
    )
    added_by_id = serializers.PrimaryKeyRelatedField(
        queryset=User.objects.all(),
        source='added_by'
    )
    description = serializers.CharField(style={'base_template': 'textarea.html'})
    height_cm = serializers.IntegerField(min_value=1)
    price = serializers.DecimalField(max_digits=8, decimal_places=2, default=0.00)
    is_available = serializers.BooleanField(default=True)
    created_at = serializers.DateTimeField(read_only=True)

    # Implementacja operacji utrwalania danych (saving instances):
    # Zob. https://www.django-rest-framework.org/api-guide/serializers/#saving-instances
    def create(self, validated_data):
        """
        Tworzy i zwraca nową instancję modelu Flower na podstawie zwalidowanych danych.
        """
        return Flower.objects.create(**validated_data)

    def update(self, instance, validated_data):
        """
        Aktualizuje istniejącą instancję modelu Flower i zwraca ją.
        """
        instance.name = validated_data.get('name', instance.name)
        instance.latin_name = validated_data.get('latin_name', instance.latin_name)
        instance.slug = validated_data.get('slug', instance.slug)
        instance.category = validated_data.get('category', instance.category)
        instance.added_by = validated_data.get('added_by', instance.added_by)
        instance.description = validated_data.get('description', instance.description)
        instance.height_cm = validated_data.get('height_cm', instance.height_cm)
        instance.price = validated_data.get('price', instance.price)
        instance.is_available = validated_data.get('is_available', instance.is_available)
        instance.save()
        return instance