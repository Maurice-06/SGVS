from django.db import models

class RegionDemographics(models.Model):
    " Modèle pour stocker les informations démographiques par région/ville. "
    region = models.CharField(max_length=100)
    state = models.CharField(max_length=100)
    city = models.CharField(max_length=100, unique=True) 
    population = models.IntegerField()
    median_income = models.IntegerField()
    urbanization_level = models.CharField(max_length=50)

    class Meta:
        verbose_name_plural = "Données Démographiques Régionales"
        
        constraints = [
            models.UniqueConstraint(fields=['region', 'state', 'city'], name='unique_location')
        ]

    def __str__(self):
        return f"{self.city}, {self.state} ({self.region})"
