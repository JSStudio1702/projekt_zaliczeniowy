import pandas as pd
import folium

file_path = 'data/FlightRecord_2026-05-04_[17-48-43].csv'
df = pd.read_csv(file_path, skiprows=1, low_memory=False)

df = df[df['OSD.latitude'] != 0]

flight_path = df[['OSD.latitude', 'OSD.longitude']].values.tolist()

start_coords = [df['OSD.latitude'].iloc[0], df['OSD.longitude'].iloc[0]]
m = folium.Map(location=start_coords, zoom_start=18, tiles='OpenStreetMap')

folium.PolyLine(
    flight_path, 
    color="red", 
    weight=3, 
    opacity=0.8,
    tooltip="Trasa lotu DJI Mini 4 Pro"
).add_to(m)

folium.Marker(
    start_coords, 
    popup="Start Lotu", 
    icon=folium.Icon(color='green', icon='play')
).add_to(m)

output_file = "mapa_lotu.html"
m.save(output_file)

print(f"Sukces! Twoja mapa została zapisana jako: {output_file}")

import matplotlib.pyplot as plt

def plot_altitude(df):
    plt.figure(figsize=(10, 5))
    plt.plot(df['OSD.height [ft]'], label='Wysokość (ft)', color='blue')
    plt.title('Profil wysokości lotu')
    plt.xlabel('Czas (próbki)')
    plt.ylabel('Wysokość [ft]')
    plt.grid(True)
    plt.legend()
    plt.show()
