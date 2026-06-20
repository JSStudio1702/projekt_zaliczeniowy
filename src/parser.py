import pandas as pd
import folium
import os


class DroneParser:
    def __init__(self, file_path):
        self.file_path = file_path
        self.df = None
        self.is_valid = False
        self.error_message = ""

        self.COL_LAT = 'OSD.latitude'
        self.COL_LNG = 'OSD.longitude'
        self.COL_ALT = 'OSD.height [ft]'

    def load_and_validate(self):
        """Ładuje plik i od razu sprawdza jego poprawność."""
        if not os.path.exists(self.file_path):
            self.is_valid = False
            self.error_message = "Plik nie istnieje."
            return False

        try:
            self.df = pd.read_csv(self.file_path, skiprows=1, low_memory=False)
            return self._run_validation()

        except Exception as e:
            self.is_valid = False
            self.error_message = f"Błąd krytyczny podczas odczytu: {e}"
            return False

    def _run_validation(self):
        """Wewnętrzna metoda walidująca (prywatna)."""
        required = [self.COL_LAT, self.COL_LNG, self.COL_ALT]

        for col in required:
            if col not in self.df.columns:
                self.is_valid = False
                self.error_message = f"Brak wymaganej kolumny: {col}"
                return False

        self.df = self.df[self.df[self.COL_LAT] != 0]

        if len(self.df) < 5:
            self.is_valid = False
            self.error_message = "Zbyt mało poprawnych danych GPS do analizy."
            return False

        self.is_valid = True
        self.error_message = "Dane poprawne."
        return True

    def get_summary(self):
        """Zwraca słownik ze statystykami lotu."""
        if not self.is_valid:
            return None

        return {
            "max_altitude_ft": self.df[self.COL_ALT].max(),
            "records_count": len(self.df),
            "start_location": [self.df[self.COL_LAT].iloc[0], self.df[self.COL_LNG].iloc[0]]
        }

    def generate_map(self, output_path="mapa_lotu.html"):
        """Generuje mapę tylko jeśli dane są poprawne."""
        if not self.is_valid:
            print(f"Nie można wygenerować mapy: {self.error_message}")
            return False

        start_coords = [self.df[self.COL_LAT].iloc[0], self.df[self.COL_LNG].iloc[0]]
        m = folium.Map(location=start_coords, zoom_start=18)

        path_data = self.df[[self.COL_LAT, self.COL_LNG]].values.tolist()
        folium.PolyLine(path_data, color="red", weight=3).add_to(m)

        m.save(output_path)
        return True
