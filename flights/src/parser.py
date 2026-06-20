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
        """Wewnętrzna metoda walidująca."""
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

    def get_chart_data(self):
        if not self.is_valid:
            return {}

        COL_TIME = 'OSD.flyTime [s]'
        COL_SPEED = 'OSD.hSpeed [MPH]'
        COL_BATTERY = 'BATTERY.chargeLevel'
        COL_GPS = 'OSD.gpsNum'
        COL_SIGNAL = 'RC.uplinkSignal'

        missing = [c for c in [COL_TIME, COL_SPEED, COL_BATTERY, COL_GPS] if c not in self.df.columns]
        if missing:
            return {}

        DETAILS_COLS = {
            "max_speed": 'DETAILS.maxHorizontalSpeed [MPH]',
            "max_height": 'DETAILS.maxHeight [ft]',
            "total_distance": 'DETAILS.totalDistance [ft]',
            "total_time": 'DETAILS.totalTime [s]',
        }
        stats = {}
        for key, col in DETAILS_COLS.items():
            if col in self.df.columns:
                val = self.df[col].iloc[0]
                if pd.isna(val):
                    stats[key] = None 
                else:
                    if key == "max_speed":
                        stats[key] = round(val * 1.60934, 1) # MPH -> km/h
                    elif key == "max_height":
                        stats[key] = round(val * 0.3048, 1)  # ft -> m
                    elif key == "total_distance":
                        stats[key] = round(val * 1607.34, 1) # mile -> m
                    else:
                        stats[key] = val
                    
        if COL_GPS in self.df.columns:
            gps_series = pd.to_numeric(self.df[COL_GPS], errors='coerce')
            min_gps = int(gps_series.min()) if not gps_series.dropna().empty else 0
            gps_status = "Stabilny" if min_gps >= 11 else "Niestabilny"
            stats["gps_status"] = f"{min_gps} sat. ({gps_status})"
        else:
            stats["gps_status"] = "Brak danych" 
       
        if COL_SIGNAL in self.df.columns:
            signal_series = pd.to_numeric(self.df[COL_SIGNAL], errors='coerce').dropna()
            
            if not signal_series.empty:
                min_signal = int(signal_series.min())
                
                stats["min_signal"] = min_signal
                
                if min_signal >= 75:
                    stats["signal_status"] = "Doskonała"
                    stats["signal_class"] = "text-success" 
                elif min_signal >= 45:
                    stats["signal_status"] = "Dobra (Chwilowe zakłócenia)"
                    stats["signal_class"] = "text-warning" 
                else:
                    stats["signal_status"] = "Krytyczna (Ryzyko utraty kontroli)"
                    stats["signal_class"] = "text-danger" 
            else:
                stats["min_signal"] = "Brak"
                stats["signal_status"] = "Brak danych"
                stats["signal_class"] = "text-muted"
        else:
            stats["min_signal"] = "Brak"
            stats["signal_status"] = "Nieobsługiwany log"
            stats["signal_class"] = "text-muted"

        signal_cols = [COL_SIGNAL] if COL_SIGNAL in self.df.columns else []
        sampled = self.df[[COL_TIME, COL_SPEED, COL_BATTERY, COL_GPS, self.COL_ALT] + signal_cols].iloc[::10].copy()
        sampled[COL_SPEED] = sampled[COL_SPEED] * 1.60934  # MPH -> km/h
        sampled[self.COL_ALT] = sampled[self.COL_ALT] * 0.3048 # ft -> m

        def _s(series):
            return [None if pd.isna(x) else x for x in series]

        return {
            "labels": _s(sampled[COL_TIME]),
            "speed": [round(x, 1) if x is not None else None for x in _s(sampled[COL_SPEED])],
            "altitude": [round(x, 1) if x is not None else None for x in _s(sampled[self.COL_ALT])],
            "battery": _s(sampled[COL_BATTERY]),
            "gps": _s(sampled[COL_GPS]),
            "signal": _s(sampled[COL_SIGNAL]) if COL_SIGNAL in self.df.columns else [],
            "summary": stats,
        }