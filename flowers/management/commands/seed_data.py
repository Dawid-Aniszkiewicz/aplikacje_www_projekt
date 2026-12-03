from decimal import Decimal

from django.contrib.auth.models import User
from django.core.management.base import BaseCommand

from flowers.models import Category, Color, Flower, CareGuide


class Command(BaseCommand):
    help = "Dodaje przykładowe dane do katalogu kwiatów"

    def handle(self, *args, **options):
        # konto admina (jeśli nie ma żadnego)
        admin = User.objects.filter(is_superuser=True).first()
        if not admin:
            admin = User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
            self.stdout.write("Utworzono konto admin / admin123")

        # kategorie
        categories = {}
        for name, slug, description in [
            ('Rośliny doniczkowe', 'rosliny-doniczkowe', 'Kwiaty i rośliny do uprawy w domu'),
            ('Kwiaty ogrodowe', 'kwiaty-ogrodowe', 'Kwiaty do sadzenia w ogrodzie i na balkonie'),
            ('Kwiaty cięte', 'kwiaty-ciete', 'Kwiaty do bukietów i wazonów'),
        ]:
            categories[slug], _ = Category.objects.get_or_create(
                slug=slug, defaults={'name': name, 'description': description}
            )

        # kolory
        colors = {}
        for name, slug in [
            ('Biały', 'bialy'), ('Czerwony', 'czerwony'), ('Różowy', 'rozowy'), ('Żółty', 'zolty'),
            ('Fioletowy', 'fioletowy'), ('Niebieski', 'niebieski'), ('Zielony', 'zielony'),
        ]:
            colors[slug], _ = Color.objects.get_or_create(slug=slug, defaults={'name': name})

        # kwiaty: nazwa, łacina, slug, kategoria, wysokość, cena, opis, kolory
        flowers = [
            ('Storczyk', 'Phalaenopsis', 'storczyk', 'rosliny-doniczkowe', 50, '49.99',
             'Popularny storczyk doniczkowy o długo utrzymujących się kwiatach.', ['bialy', 'rozowy', 'fioletowy']),
            ('Monstera', 'Monstera deliciosa', 'monstera', 'rosliny-doniczkowe', 120, '89.00',
             'Duża roślina o charakterystycznych dziurawych liściach.', ['zielony']),
            ('Skrzydłokwiat', 'Spathiphyllum', 'skrzydlokwiat', 'rosliny-doniczkowe', 60, '35.00',
             'Łatwa w uprawie roślina z białymi kwiatami, dobrze rośnie w cieniu.', ['bialy']),
            ('Fiołek afrykański', 'Saintpaulia', 'fiolek-afrykanski', 'rosliny-doniczkowe', 15, '19.99',
             'Niewielka roślina kwitnąca prawie przez cały rok.', ['fioletowy', 'rozowy', 'bialy']),
            ('Tulipan', 'Tulipa', 'tulipan', 'kwiaty-ogrodowe', 40, '3.50',
             'Wiosenny kwiat cebulowy w wielu kolorach.', ['czerwony', 'zolty', 'rozowy', 'bialy']),
            ('Słonecznik', 'Helianthus annuus', 'slonecznik', 'kwiaty-ogrodowe', 200, '6.00',
             'Wysoka roślina z dużymi żółtymi kwiatami.', ['zolty']),
            ('Lawenda', 'Lavandula angustifolia', 'lawenda', 'kwiaty-ogrodowe', 50, '15.00',
             'Pachnąca roślina o fioletowych kwiatach, lubi słońce.', ['fioletowy']),
            ('Hortensja', 'Hydrangea macrophylla', 'hortensja', 'kwiaty-ogrodowe', 100, '45.00',
             'Krzew z dużymi kulistymi kwiatostanami.', ['niebieski', 'rozowy', 'bialy']),
            ('Róża', 'Rosa', 'roza', 'kwiaty-ciete', 70, '8.00',
             'Klasyczny kwiat do bukietów.', ['czerwony', 'bialy', 'rozowy', 'zolty']),
            ('Gerbera', 'Gerbera jamesonii', 'gerbera', 'kwiaty-ciete', 45, '6.50',
             'Kolorowy kwiat cięty, długo trzyma się w wazonie.', ['czerwony', 'zolty', 'rozowy']),
            ('Lilia', 'Lilium', 'lilia', 'kwiaty-ciete', 90, '12.00',
             'Duże, mocno pachnące kwiaty.', ['bialy', 'rozowy']),
            ('Piwonia', 'Paeonia', 'piwonia', 'kwiaty-ciete', 80, '14.00',
             'Pełne, pachnące kwiaty kwitnące na początku lata.', ['rozowy', 'bialy']),
        ]
        for name, latin, slug, category, height, price, description, color_slugs in flowers:
            flower, created = Flower.objects.get_or_create(
                slug=slug,
                defaults={
                    'name': name,
                    'latin_name': latin,
                    'category': categories[category],
                    'added_by': admin,
                    'description': description,
                    'height_cm': height,
                    'price': Decimal(price),
                },
            )
            if created:
                flower.colors.set([colors[c] for c in color_slugs])

        # porady: kwiat, światło, podlewanie, bezpieczny dla zwierząt, porada
        guides = [
            ('storczyk', 'polcien', 1, True, 'Podlewać przez zanurzenie doniczki, nie lać wody na liście.'),
            ('monstera', 'polcien', 1, False, 'Przecierać liście z kurzu, unikać bezpośredniego słońca.'),
            ('skrzydlokwiat', 'cien', 2, False, 'Dobrze znosi cień, lubi wilgotne powietrze.'),
            ('fiolek-afrykanski', 'polcien', 2, True, 'Podlewać od spodu, woda nie może trafiać na liście.'),
            ('lawenda', 'slonce', 1, False, 'Potrzebuje dużo słońca i przepuszczalnej gleby.'),
            ('slonecznik', 'slonce', 3, True, 'Wysokie odmiany warto podeprzeć palikiem.'),
        ]
        for slug, light, watering, pet_safe, tips in guides:
            CareGuide.objects.get_or_create(
                flower=Flower.objects.get(slug=slug),
                defaults={'light': light, 'watering_per_week': watering, 'is_pet_safe': pet_safe, 'tips': tips},
            )

        self.stdout.write(self.style.SUCCESS(
            f"Gotowe: {Category.objects.count()} kategorie, {Color.objects.count()} kolorów, "
            f"{Flower.objects.count()} kwiatów, {CareGuide.objects.count()} porad."
        ))