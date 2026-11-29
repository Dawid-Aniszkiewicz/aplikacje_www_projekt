from django.contrib import admin
from .models import Category, Color, Flower, CareGuide


@admin.register(Category)
class CategoryAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug', 'flowers_count', 'created_at')
    search_fields = ('name', 'description')
    prepopulated_fields = {'slug': ('name',)}

    # Dekorator @admin.display formatuje niestandardowe kolumny na liście rekordów
    # Zob. https://docs.djangoproject.com/en/6.1/ref/contrib/admin/#django.contrib.admin.display
    @admin.display(description="Liczba kwiatów")
    def flowers_count(self, obj):
        return obj.flowers.count()


@admin.register(Color)
class ColorAdmin(admin.ModelAdmin):
    list_display = ('name', 'slug')
    search_fields = ('name',)
    prepopulated_fields = {'slug': ('name',)}


@admin.register(Flower)
class FlowerAdmin(admin.ModelAdmin):
    list_display = ('name', 'latin_name', 'category', 'height_cm', 'price', 'is_available')
    list_filter = ('category', 'is_available', 'colors')
    search_fields = ('name', 'latin_name', 'description')
    prepopulated_fields = {'slug': ('name',)}
    list_editable = ('price', 'is_available')
    filter_horizontal = ('colors',)

    fieldsets = (
        ("Podstawowe informacje", {
            'fields': ('name', 'latin_name', 'slug', 'category', 'colors', 'added_by', 'description')
        }),
        ("Szczegóły", {
            'fields': ('height_cm', 'price', 'is_available')
        }),
    )


@admin.register(CareGuide)
class CareGuideAdmin(admin.ModelAdmin):
    list_display = ('flower', 'light', 'watering_per_week', 'is_pet_safe')
    list_filter = ('light', 'is_pet_safe')