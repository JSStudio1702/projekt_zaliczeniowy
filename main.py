from src.parser import DroneParser

parser = DroneParser("data/FlightRecord_2026-05-04_[17-48-43].csv")

if parser.load_and_validate():
    print("Dane są OK!")
    print(f"Statystyki: {parser.get_summary()}")
    parser.generate_map()
else:
    print(f"Ups! Coś poszło nie tak: {parser.error_message}")