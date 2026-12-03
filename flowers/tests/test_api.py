from decimal import Decimal

from django.contrib.auth.models import User
from rest_framework import status
from rest_framework.test import APITestCase

from flowers.models import Category, Color, Flower, CareGuide


class FlowerAPITests(APITestCase):
    # dane wspólne dla wszystkich testów
    def setUp(self):
        self.user = User.objects.create_user('ewa', 'ewa@example.com', 'TrudneHaslo123')
        self.category = Category.objects.create(name='Rośliny doniczkowe', slug='rosliny-doniczkowe')
        self.empty_category = Category.objects.create(name='Pusta', slug='pusta')
        self.white = Color.objects.create(name='Biały', slug='bialy')
        self.flower = Flower.objects.create(
            name='Skrzydłokwiat', latin_name='Spathiphyllum', slug='skrzydlokwiat',
            category=self.category, added_by=self.user, description='Roślina do cienia',
            height_cm=60, price=Decimal('35.00')
        )
        self.flower.colors.add(self.white)
        CareGuide.objects.create(flower=self.flower, light='cien', watering_per_week=2, is_pet_safe=True)

    def login(self):
        response = self.client.post('/api/token/', {'username': 'ewa', 'password': 'TrudneHaslo123'})
        self.client.credentials(HTTP_AUTHORIZATION='Bearer ' + response.data['access'])

    def new_flower_data(self):
        return {
            'name': 'Mak', 'latin_name': 'Papaver', 'slug': 'mak', 'category': self.category.id,
            'description': 'Czerwony mak polny', 'height_cm': 60, 'price': '5.00', 'color_ids': [self.white.id]
        }

    # 200: lista kwiatów dostępna bez logowania
    def test_flower_list_public(self):
        response = self.client.get('/flowers/api/v1/flowers/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data), 1)
        self.assertIn('short_description', response.data[0])

    # 401: dodawanie kwiatu bez tokena
    def test_create_flower_without_token(self):
        response = self.client.post('/flowers/api/v1/flowers/', self.new_flower_data(), format='json')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)

    # 201: dodanie kwiatu z tokenem, autor ustawiany automatycznie
    def test_create_flower_with_token(self):
        self.login()
        response = self.client.post('/flowers/api/v1/flowers/', self.new_flower_data(), format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(response.data['added_by_username'], 'ewa')

    # 400: walidacja - dostępny kwiat z ceną 0
    def test_validation_price_zero(self):
        self.login()
        response = self.client.patch(f'/flowers/api/v1/flowers/{self.flower.id}/', {'price': '0'}, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('price', response.data)

    # 400: walidacja - za wysoki kwiat i zła nazwa łacińska
    def test_validation_height_and_latin_name(self):
        self.login()
        data = self.new_flower_data()
        data['height_cm'] = 900
        data['latin_name'] = 'papaver1'
        response = self.client.post('/flowers/api/v1/flowers/', data, format='json')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        self.assertIn('height_cm', response.data)
        self.assertIn('latin_name', response.data)

    # 400: nie można usunąć kategorii z kwiatami, pustą można (204)
    def test_delete_category(self):
        self.login()
        response = self.client.delete(f'/flowers/api/v1/categories/{self.category.id}/')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        response = self.client.delete(f'/flowers/api/v1/categories/{self.empty_category.id}/')
        self.assertEqual(response.status_code, status.HTTP_204_NO_CONTENT)

    # akcja recommended: kwiaty do cienia, zły parametr -> 400
    def test_recommended_by_light(self):
        response = self.client.get('/flowers/api/v1/flowers/recommended/?light=cien')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data[0]['name'], 'Skrzydłokwiat')
        response = self.client.get('/flowers/api/v1/flowers/recommended/?light=slonce')
        self.assertEqual(response.data, [])
        response = self.client.get('/flowers/api/v1/flowers/recommended/')
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)

    # akcja toggle_available: przełącza dostępność
    def test_toggle_available(self):
        self.login()
        response = self.client.post(f'/flowers/api/v1/flowers/{self.flower.id}/toggle_available/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.flower.refresh_from_db()
        self.assertFalse(self.flower.is_available)

    # rejestracja: różne hasła -> 400, poprawne dane -> 201
    def test_register(self):
        data = {'username': 'adam', 'email': 'adam@example.com',
                'password': 'TrudneHaslo123', 'password_confirm': 'InneHaslo123'}
        response = self.client.post('/flowers/api/register/', data)
        self.assertEqual(response.status_code, status.HTTP_400_BAD_REQUEST)
        data['password_confirm'] = 'TrudneHaslo123'
        response = self.client.post('/flowers/api/register/', data)
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

    # /api/me/: bez tokena 401, z tokenem dane użytkownika
    def test_me(self):
        response = self.client.get('/flowers/api/me/')
        self.assertEqual(response.status_code, status.HTTP_401_UNAUTHORIZED)
        self.login()
        response = self.client.get('/flowers/api/me/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['username'], 'ewa')
        self.assertEqual(response.data['flowers_count'], 1)

    # statystyki katalogu
    def test_summary(self):
        response = self.client.get('/flowers/api/v1/summary/')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(response.data['total_flowers'], 1)
        self.assertEqual(response.data['pet_safe_flowers'], 1)

    # strony HTML
    def test_html_pages(self):
        self.assertEqual(self.client.get('/flowers/').status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get('/flowers/kwiat/skrzydlokwiat/').status_code, status.HTTP_200_OK)
        self.assertEqual(self.client.get('/flowers/kwiat/nie-ma/').status_code, status.HTTP_404_NOT_FOUND)