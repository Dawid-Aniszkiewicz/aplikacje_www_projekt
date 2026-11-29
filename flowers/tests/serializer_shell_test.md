# Test serializatora FlowerSerializer

## 1. Serializacja obiektu Flower do formatu JSON

```python
import io
from flowers.models import Flower
from flowers.serializers import FlowerSerializer
from rest_framework.renderers import JSONRenderer

flower = Flower.objects.get(slug='storczyk')
serializer = FlowerSerializer(flower)
print(serializer.data)
json_bytes = JSONRenderer().render(serializer.data)
print(json_bytes)
```

Wynik:
```
b'{"id":2,"name":"Storczyk","latin_name":"Phalaenopsis","slug":"storczyk","category_id":2,"added_by_id":1,"description":"Popularny storczyk doniczkowy o d\xc5\x82ugo utrzymuj\xc4\x85cych si\xc4\x99 kwiatach.","height_cm":50,"price":"49.99","is_available":true,"created_at":"2026-11-29T21:32:16.684668+01:00"}'
```

## 2. Deserializacja i utworzenie nowego obiektu w bazie danych

```python
from rest_framework.parsers import JSONParser

stream = io.BytesIO(json_bytes)
data = JSONParser().parse(stream)
data['name'] = "Storczyk bialy"
data['slug'] = "storczyk-bialy"
deserializer = FlowerSerializer(data=data)
if deserializer.is_valid():
    print("Dane są poprawne!")
    print(deserializer.validated_data)
    new_flower = deserializer.save()
    print(f"Utworzono kwiat o id={new_flower.id}")
else:
    print("Błędy walidacji:", deserializer.errors)
```

Wynik:
```
Dane są poprawne!
{'name': 'Storczyk bialy', 'latin_name': 'Phalaenopsis', 'slug': 'storczyk-bialy', 'category': <Category: Rośliny doniczkowe>, 'added_by': <User: admin>, 'description': 'Popularny storczyk doniczkowy o długo utrzymujących się kwiatach.', 'height_cm': 50, 'price': Decimal('49.99'), 'is_available': True}
Utworzono kwiat o id=14
```

## 3. Deserializacja z niepoprawnymi danymi

```python
invalid_data = {
    'name': '',
    'height_cm': -5
}
bad_serializer = FlowerSerializer(data=invalid_data)
print("Czy poprawne?", bad_serializer.is_valid())
print("Błędy:", bad_serializer.errors)
```

Wynik:
```
Czy poprawne? False
Błędy: {'name': [ErrorDetail(string='To pole nie może być puste.', code='blank')], 'slug': [ErrorDetail(string='To pole jest wymagane.', code='required')], 'category_id': [ErrorDetail(string='To pole jest wymagane.', code='required')], 'added_by_id': [ErrorDetail(string='To pole jest wymagane.', code='required')], 'description': [ErrorDetail(string='To pole jest wymagane.', code='required')], 'height_cm': [ErrorDetail(string='Upewnij się, że ta wartość jest większa lub równa 1.', code='min_value')]}
```