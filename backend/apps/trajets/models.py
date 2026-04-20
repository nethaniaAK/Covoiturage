"""
SHAREWAY — apps/trajets/models.py
"""
from django.db import models
from django.conf import settings
from django.utils import timezone


class Trajet(models.Model):
    TYPE_CHOICES = [
        ('offre',   'Offre de trajet'),
        ('demande', 'Demande de trajet'),
    ]
    STATUT_CHOICES = [
        ('actif',   'Actif'),
        ('complet', 'Complet'),
        ('annule',  'Annulé'),
        ('termine', 'Terminé'),
    ]

    utilisateur    = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='trajets'
    )
    type_trajet    = models.CharField(max_length=7, choices=TYPE_CHOICES)

    # Itinéraire
    point_depart   = models.CharField(max_length=255)
    point_arrivee  = models.CharField(max_length=255)
    lat_depart     = models.FloatField()
    lng_depart     = models.FloatField()
    lat_arrivee    = models.FloatField()
    lng_arrivee    = models.FloatField()

    # Horaire
    heure_depart   = models.TimeField()
    date_trajet    = models.DateField()

    # Spécifique offre
    nb_places_dispo = models.PositiveSmallIntegerField(default=1)

    # Récurrence
    jours_semaine  = models.CharField(
        max_length=20, blank=True,
        help_text="Jours comma-séparés : 0=Lun … 6=Dim. Ex: '0,1,2,3,4'"
    )

    commentaire    = models.TextField(blank=True)
    statut         = models.CharField(max_length=8, choices=STATUT_CHOICES, default='actif')
    date_creation  = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'trajet'
        ordering = ['-date_creation']
        verbose_name = 'Trajet'
        verbose_name_plural = 'Trajets'

    def __str__(self):
        return f"[{self.type_trajet}] {self.point_depart} → {self.point_arrivee} @ {self.heure_depart}"
