import pytest
from src.parser import DroneParser


def make_csv(tmp_path, rows, filename="flight.csv"):
    """Pomocnik: tworzy plik CSV z dummy pierwszym wierszem (skiprows=1)."""
    header = "OSD.latitude,OSD.longitude,OSD.height [ft]"
    lines = ["DUMMY ROW", header] + [",".join(str(v) for v in row) for row in rows]
    path = tmp_path / filename
    path.write_text("\n".join(lines), encoding="utf-8")
    return str(path)


def valid_rows():
    return [
        [52.1, 21.0, 100],
        [52.2, 21.1, 110],
        [52.3, 21.2, 120],
        [52.4, 21.3, 130],
        [52.5, 21.4, 140],
    ]


def test_file_not_found():
    parser = DroneParser("nieistniejacy_plik.csv")
    assert parser.load_and_validate() is False
    assert "Plik nie istnieje" in parser.error_message


def test_missing_column(tmp_path):
    path = tmp_path / "bad.csv"
    path.write_text("DUMMY\nOSD.latitude,OSD.longitude\n52.1,21.0\n", encoding="utf-8")
    parser = DroneParser(str(path))
    assert parser.load_and_validate() is False
    assert "Brak wymaganej kolumny" in parser.error_message


def test_too_few_gps_records(tmp_path):
    # Same zera — po czyszczeniu zostanie 0 rekordów
    path = make_csv(tmp_path, [[0.0, 0.0, 10]] * 10)
    parser = DroneParser(path)
    assert parser.load_and_validate() is False
    assert "Zbyt mało" in parser.error_message


def test_valid_data(tmp_path):
    path = make_csv(tmp_path, valid_rows())
    parser = DroneParser(path)
    assert parser.load_and_validate() is True
    assert parser.is_valid is True


def test_get_summary_when_invalid():
    parser = DroneParser("nie_istnieje.csv")
    parser.load_and_validate()
    assert parser.get_summary() is None


def test_get_summary_structure(tmp_path):
    path = make_csv(tmp_path, valid_rows())
    parser = DroneParser(path)
    parser.load_and_validate()
    summary = parser.get_summary()
    assert summary is not None
    assert summary["max_altitude_ft"] == 140
    assert summary["records_count"] == 5
    assert summary["start_location"] == [52.1, 21.0]
