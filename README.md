# SkyData 🚀

SkyData to aplikacja webowa napisana w Django, służąca do przesyłania, parsowania oraz zaawansowanej analizy logów telemetrycznych z lotów dronów (DJI). System automatycznie przetwarza surowe pliki CSV na interaktywne wykresy i wskaźniki bezpieczeństwa lotu.

W folderze data znajdują się gotowe pliki CSV wyeksportowane z DJI Mini 4 Pro służące do prezentacji działania aplikacji. 

## Główne funkcjonalności
- **Dashboard typu All-in-One:** Jednoczesny podgląd listy lotów oraz szybki formularz dodawania nowych logów bezpośrednio na stronie głównej.
- **Parser CSV:** Wbudowana obsługa błędów za pomocą biblioteki `pandas`. System weryfikuje nagłówki DJI (np. `RC.uplinkSignal`, `OSD.flyTime [s]`) i blokuje niepoprawne pliki za pomocą komunikatów *Django Messages*.
- **Wykresy Dual-Axis (Chart.js):** Dynamiczna oś czasu łącząca prędkość, wysokość oraz jakość sygnału RC (uplink) na jednym wykresie z niezależnymi skalami Y.
- **Analiza Bezpieczeństwa:** Automatyczne obliczanie wartości krytycznych (np. najniższy zarejestrowany sygnał kontrolera) i kategoryzacja statusu lotu (*Doskonały, Ostrzeżenie, Krytyczny*).
- **Bezpieczne usuwanie (Windows-safe):** Zaimplementowana obsługa wyjątków `PermissionError [WinError 32]` gwarantująca stabilność czyszczenia bazy danych, nawet gdy plik jest blokowany przez procesy systemowe.

## Technologia
- **Backend:** Python 3.x, Django 5.x, Pandas
- **Frontend:** HTML5, Bootstrap 5, Bootstrap Icons, JavaScript (ES6)
- **Wykresy:** Chart.js
- **Baza danych:** SQLite3

## Struktura Projektu (Kluczowe pliki)
```text
SkyData/
│
├── app/
│   ├── flights/
│   │   ├── templates/flights/
│   │   │   ├── flight_list.html   # Panel główny z tabelą i formularzem
│   │   │   └── detail.html        # Ekran szczegółów lotu z wykresem Chart.js
│   │   │
│   │   ├── models.py              # Definicja modelu Flight
│   │   ├── views.py               # Logika biznesowa (CRUD, upload, redirect, messages)
│   │   ├── urls.py                # Mapowanie ścieżek URL aplikacji
│   │   └── parser.py              # Silnik przetwarzający pliki CSV (Pandas)
│   │
│   └── manage.py