from rest_framework import serializers
from django.utils import timezone
from .models import Category, Color, Flower, CareGuide
from django.contrib.auth.models import User
from django.contrib.auth.password_validation import validate_password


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


class CategorySerializer(serializers.ModelSerializer):
    flowers_count = serializers.IntegerField(source='flowers.count', read_only=True)

    class Meta:
        model = Category
        fields = ['id', 'name', 'slug', 'description', 'flowers_count', 'created_at']
        read_only_fields = ['id', 'created_at', 'flowers_count']


class ColorSerializer(serializers.ModelSerializer):
    class Meta:
        model = Color
        fields = ['id', 'name', 'slug']
        read_only_fields = ['id']


class CareGuideSerializer(serializers.ModelSerializer):
    flower_name = serializers.ReadOnlyField(source='flower.name')
    light_display = serializers.CharField(source='get_light_display', read_only=True)

    class Meta:
        model = CareGuide
        fields = ['id', 'flower', 'flower_name', 'light', 'light_display',
                  'watering_per_week', 'is_pet_safe', 'tips']
        read_only_fields = ['id']


class FlowerModelSerializer(serializers.ModelSerializer):
    # 1. Pola pomocnicze tylko do odczytu (zamiast samych kluczy obcych ID)
    category_name = serializers.ReadOnlyField(source='category.name')
    added_by_username = serializers.ReadOnlyField(source='added_by.username')

    # 2. Obsługa relacji ManyToMany (Kolory):
    # - w odpowiedziach GET zwracamy pełne obiekty kolorów (id, name, slug)
    colors_details = ColorSerializer(source='colors', many=True, read_only=True)
    # - w żądaniach POST/PUT/PATCH przyjmujemy tablicę identyfikatorów, np. "color_ids": [1, 2]
    color_ids = serializers.PrimaryKeyRelatedField(
        many=True,
        queryset=Color.objects.all(),
        source='colors',
        write_only=True,
        required=False
    )

    care_guide = CareGuideSerializer(read_only=True)

    # 3. Pola dynamiczne wyliczane metodą (SerializerMethodField)
    price_category = serializers.SerializerMethodField()
    days_in_catalog = serializers.SerializerMethodField()

    class Meta:
        model = Flower
        fields = [
            'id', 'name', 'latin_name', 'slug', 'category', 'category_name',
            'added_by', 'added_by_username', 'colors_details', 'color_ids',
            'description', 'height_cm', 'price', 'price_category', 'is_available',
            'care_guide', 'days_in_catalog', 'created_at', 'updated_at'
        ]
        read_only_fields = ['id', 'added_by', 'created_at', 'updated_at']

    def get_price_category(self, obj) -> str:
        """Zwraca kategorię cenową kwiatu: tani, średni lub drogi."""
        if obj.price < 20:
            return "tani"
        elif obj.price < 100:
            return "średni"
        return "drogi"

    def get_days_in_catalog(self, obj) -> int:
        """Oblicza liczbę pełnych dni, od kiedy kwiat jest w katalogu."""
        delta = timezone.now() - obj.created_at
        return delta.days

    # Walidacja na poziomie pojedynczego pola: maksymalna wysokość
    def validate_height_cm(self, value):
        if value > 500:
            raise serializers.ValidationError("Kwiat nie może mieć więcej niż 500 cm wysokości.")
        return value

    # Walidacja na poziomie pojedynczego pola: nazwa łacińska
    def validate_latin_name(self, value):
        if value:
            if not value.replace(' ', '').isalpha():
                raise serializers.ValidationError("Nazwa łacińska może zawierać tylko litery i spacje.")
            if not value[0].isupper():
                raise serializers.ValidationError("Nazwa łacińska musi zaczynać się wielką literą.")
        return value

    # Walidacja krzyżowa na poziomie całego obiektu (obsługuje również częściowy PATCH!)
    def validate(self, attrs):
        # Pobieramy wartości ze słownika attrs, a przy metodzie PATCH posiłkujemy się istniejącą instancją
        name = attrs.get('name', getattr(self.instance, 'name', ''))
        latin_name = attrs.get('latin_name', getattr(self.instance, 'latin_name', ''))
        price = attrs.get('price', getattr(self.instance, 'price', 0))
        is_available = attrs.get('is_available', getattr(self.instance, 'is_available', True))

        # Reguła biznesowa 1: dostępny kwiat musi mieć cenę większą niż 0.00 PLN
        if is_available and price <= 0:
            raise serializers.ValidationError({
                "price": "Dostępny kwiat musi mieć cenę większą niż 0.00 PLN."
            })

        # Reguła biznesowa 2: nazwa łacińska nie może być taka sama jak nazwa polska
        if latin_name and name.lower() == latin_name.lower():
            raise serializers.ValidationError({
                "latin_name": "Nazwa łacińska nie może być taka sama jak nazwa polska."
            })

        return attrs


class FlowerListSerializer(serializers.ModelSerializer):
    # serializator listy
    category_name = serializers.ReadOnlyField(source='category.name')
    colors_count = serializers.IntegerField(source='colors.count', read_only=True)
    short_description = serializers.SerializerMethodField()
    price_category = serializers.SerializerMethodField()

    class Meta:
        model = Flower
        fields = [
            'id', 'name', 'latin_name', 'slug', 'category_name', 'price',
            'price_category', 'is_available', 'short_description', 'colors_count'
        ]

    # skrót opisu
    def get_short_description(self, obj) -> str:
        if len(obj.description) > 80:
            return obj.description[:80] + "..."
        return obj.description

    # tani / średni / drogi
    def get_price_category(self, obj) -> str:
        if obj.price < 20:
            return "tani"
        elif obj.price < 100:
            return "średni"
        return "drogi"


class UserRegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(
        write_only=True,
        required=True,
        validators=[validate_password],
        style={'input_type': 'password'}
    )
    password_confirm = serializers.CharField(
        write_only=True,
        required=True,
        style={'input_type': 'password'}
    )

    class Meta:
        model = User
        fields = [
            'id', 'username', 'email', 'first_name', 'last_name',
            'password', 'password_confirm'
        ]

    def validate_email(self, value):
        if value and User.objects.filter(email__iexact=value).exists():
            raise serializers.ValidationError("Użytkownik z tym adresem e-mail już istnieje.")
        return value

    def validate(self, attrs):
        if attrs['password'] != attrs['password_confirm']:
            raise serializers.ValidationError({"password_confirm": "Podane hasła nie są identyczne."})
        return attrs

    def create(self, validated_data):
        validated_data.pop('password_confirm')

        # Tworzenie użytkownika z bezpiecznym haszowaniem hasła (PBKDF2)
        user = User.objects.create_user(
            username=validated_data['username'],
            email=validated_data.get('email', ''),
            password=validated_data['password'],
            first_name=validated_data.get('first_name', ''),
            last_name=validated_data.get('last_name', '')
        )
        return user


class CurrentUserSerializer(serializers.ModelSerializer):
    # dane zalogowanego użytkownika
    flowers_count = serializers.IntegerField(source='added_flowers.count', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name', 'date_joined', 'flowers_count']
        read_only_fields = ['id', 'username', 'date_joined']