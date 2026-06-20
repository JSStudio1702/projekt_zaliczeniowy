from django.db import models

# Create your models here.
class Flight(models.Model):
    title = models.CharField(max_length=200)
    date_uploaded = models.DateTimeField(auto_now_add=True)
    max_altitude = models.FloatField(null=True, blank=True)
    csv_file = models.FileField(upload_to='flight_logs/')
    
    def __str__(self):
        return f"{self.title} ({self.date_uploaded.strftime('%Y-%m-%d')})"