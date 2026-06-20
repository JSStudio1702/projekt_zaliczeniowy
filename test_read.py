# test_read.py
file_path = 'data/FlightRecord_2025-07-16_[21-47-06].csv'

try:
    with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
        head = [next(f) for _ in range(10)]
        print("--- POCZĄTEK PLIKU ---")
        for line in head:
            print(line)
except Exception as e:
    print(f"Błąd odczytu: {e}")