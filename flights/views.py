from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.conf import settings
from django.http import FileResponse, Http404
from django.views.decorators.clickjacking import xframe_options_exempt
from django.urls import reverse
from .forms import FlightUploadForm
from .models import Flight
from .src.parser import DroneParser
import os
import json

# Create your views here.
def flight_list(request):
    flights = Flight.objects.all().order_by('-date_uploaded')
    return render(request, 'flights/list.html', {'flights': flights})

def upload_flight(request):
    if request.method == 'POST':
        form = FlightUploadForm(request.POST, request.FILES)
        if form.is_valid():
            flight_instance = form.save()
            
            parser = DroneParser(flight_instance.csv_file.path)
            
            if parser.load_and_validate():
                stats = parser.get_summary()
                flight_instance.max_altitude = stats['max_altitude_ft']
                flight_instance.save()
                
                map_filename = f"map_{flight_instance.id}.html"
                map_path = os.path.join(settings.MEDIA_ROOT, 'maps', map_filename)
                
                os.makedirs(os.path.dirname(map_path), exist_ok=True)
                
                parser.generate_map(map_path)
                
                messages.success(request, "Lot został pomyślnie przetworzony!")
                return redirect('flight_list')
            else:
                error_msg = parser.error_message
                flight_instance.delete() 
                messages.error(request, f"Błąd walidacji pliku: {error_msg}")
    else:
        form = FlightUploadForm()
    
    return redirect('flight_list')

def flight_detail(request, flight_id):
    flight = get_object_or_404(Flight, pk=flight_id)
    parser = DroneParser(flight.csv_file.path)
    map_url = reverse('flight_map', args=[flight.id])

    chart_data = {}
    if parser.load_and_validate() and hasattr(parser, 'get_chart_data'):
        chart_data = parser.get_chart_data()

    return render(request, 'flights/detail.html', {
        'flight': flight,
        'map_url': map_url,
        'chart_data_json': json.dumps(chart_data),
    })

@xframe_options_exempt
def serve_map(request, flight_id):
    map_path = os.path.join(settings.MEDIA_ROOT, 'maps', f'map_{flight_id}.html')
    if not os.path.exists(map_path):
        raise Http404
    return FileResponse(open(map_path, 'rb'), content_type='text/html')

def delete_flight(request, flight_id):
    flight = get_object_or_404(Flight, id=flight_id)
    
    # if flight.csv_file:
    #     flight.csv_file.delete(save=False)
        
    flight.delete()
    
    return redirect('flight_list')