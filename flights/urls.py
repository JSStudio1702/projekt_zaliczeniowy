from django.urls import path
from . import views

urlpatterns = [
    path('upload/', views.upload_flight, name='upload_flight'),
    path('list/', views.flight_list, name='flight_list'),
    path('<int:flight_id>/', views.flight_detail, name='flight_detail'),
    path('<int:flight_id>/map/', views.serve_map, name='flight_map'),
    path('<int:flight_id>/delete/', views.delete_flight, name='delete_flight'),
]