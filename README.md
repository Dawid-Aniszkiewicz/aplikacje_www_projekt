# Katalog Kwiatów – Aplikacje WWW 2026Z

Projekt zaliczeniowy z przedmiotu Aplikacje WWW. REST API w Django 6.1 i Django REST Framework
do przeglądania katalogu kwiatów: kategorie, kolory, porady pielęgnacyjne oraz konta użytkowników z logowaniem JWT.

Autor: Dawid Aniszkiewicz

## Wymagania

- Python 3.13+
- Git

## Uruchomienie

```bash
git clone https://github.com/Dawid-Aniszkiewicz/aplikacje_www_projekt.git
cd aplikacje_www_projekt

python -m venv .venv
# Windows (PowerShell):  .venv\Scripts\Activate.ps1
# Windows (cmd):         .venv\Scripts\activate.bat
# Linux / macOS:         source .venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py seed_data
python manage.py runserver
```

`python manage.py seed_data` dodaje przykładowe dane: 3 kategorie, 7 kolorów, 12 kwiatów i 6 porad pielęgnacyjnych.
Jeśli w bazie nie ma jeszcze administratora, tworzy konto **admin / admin123**.
Polecenie można uruchamiać wielokrotnie – istniejące dane nie są dublowane.

## Modele

| Model | Opis | Relacje |
|---|---|---|
| `Category` | kategoria kwiatów (doniczkowe, ogrodowe, cięte) | – |
| `Flower` | kwiat: nazwa, nazwa łacińska, wysokość, cena, dostępność | `ForeignKey` → Category, User |
| `Color` | kolor kwiatów | `ManyToManyField` ↔ Flower |
| `CareGuide` | porada pielęgnacyjna: nasłonecznienie, podlewanie, bezpieczeństwo dla zwierząt | `OneToOneField` → Flower |

## Strony HTML

| Adres | Co pokazuje |
|---|---|
| `/` | przekierowanie na `/flowers/` |
| `/flowers/` | alfabetyczny spis kwiatów (A–Z) |
| `/flowers/kwiat/<slug>/` | szczegóły kwiatu, np. `/flowers/kwiat/storczyk/` |
| `/flowers/about/` | krótki opis aplikacji |
| `/admin/` | panel administracyjny Django |

## Logowanie (JWT)

| Metoda | Adres | Opis |
|---|---|---|
| POST | `/flowers/api/register/` | rejestracja nowego konta (`username`, `email`, `password`, `password_confirm`) |
| POST | `/api/token/` | logowanie – zwraca token `access` i `refresh` |
| POST | `/api/token/refresh/` | nowy token `access` na podstawie `refresh` |
| POST | `/api/token/verify/` | sprawdzenie, czy token jest ważny |
| GET, PUT, PATCH | `/flowers/api/me/` | dane zalogowanego użytkownika i ich edycja |

Token dołącza się do zapytań w nagłówku: `Authorization: Bearer <access_token>`.
Bez logowania API pozwala tylko na odczyt (GET). Dodawanie, edycja i usuwanie wymagają zalogowania.

## REST API (`/flowers/api/v1/`)

| Metoda | Adres | Opis |
|---|---|---|
| GET | `/flowers/api/v1/` | spis wszystkich zasobów API |
| GET, POST | `/flowers/api/v1/flowers/` | lista kwiatów / dodanie kwiatu (autorem jest zalogowany użytkownik) |
| GET, PUT, PATCH, DELETE | `/flowers/api/v1/flowers/<id>/` | szczegóły, edycja i usunięcie kwiatu |
| GET | `/flowers/api/v1/flowers/recommended/?light=cien` | kwiaty dobrane do nasłonecznienia (`slonce`, `polcien`, `cien`), opcjonalnie `&pet_safe=true` |
| POST | `/flowers/api/v1/flowers/<id>/toggle_available/` | włączenie / wyłączenie dostępności kwiatu |
| GET | `/flowers/api/v1/flowers/my_flowers/` | kwiaty dodane przez zalogowanego użytkownika, opcjonalnie `?is_available=false` |
| GET, POST | `/flowers/api/v1/categories/` | lista kategorii z liczbą kwiatów / dodanie kategorii |
| GET, PUT, PATCH, DELETE | `/flowers/api/v1/categories/<id>/` | szczegóły, edycja, usunięcie (nie można usunąć kategorii z kwiatami) |
| GET | `/flowers/api/v1/categories/<id>/flowers/` | dostępne kwiaty z danej kategorii |
| GET, POST | `/flowers/api/v1/colors/` | lista kolorów / dodanie koloru |
| GET, PUT, PATCH, DELETE | `/flowers/api/v1/colors/<id>/` | szczegóły, edycja i usunięcie koloru |
| GET, POST | `/flowers/api/v1/care-guides/` | lista porad pielęgnacyjnych / dodanie porady |
| GET, PUT, PATCH, DELETE | `/flowers/api/v1/care-guides/<id>/` | szczegóły, edycja i usunięcie porady |
| GET | `/flowers/api/v1/summary/` | statystyki katalogu: liczba kwiatów, średnia / min / max cena, kwiaty w kategoriach |

Lista kwiatów zawiera skrót opisu, liczbę kolorów i `price_category` (tani / średni / drogi),
a szczegóły kwiatu – kolory, poradę pielęgnacyjną i liczbę dni w katalogu.

## Walidacja danych kwiatu

- wysokość nie może przekraczać 500 cm,
- nazwa łacińska może zawierać tylko litery i spacje i musi zaczynać się wielką literą,
- dostępny kwiat musi mieć cenę większą niż 0.00 PLN,
- nazwa łacińska nie może być taka sama jak nazwa polska.

## Testy

```bash
python manage.py test flowers
```

12 testów automatycznych (`APITestCase`) w `flowers/tests/test_api.py` sprawdza m.in. listę i dodawanie kwiatów,
walidację danych, logowanie tokenem, rejestrację, `/api/me/`, rekomendacje, statystyki i strony HTML
(kody 200, 201, 204, 400, 401, 404). Testy działają na osobnej, tymczasowej bazie.
