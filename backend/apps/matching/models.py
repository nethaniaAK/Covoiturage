"""
SHAREWAY — apps/matching/models.py
"""
from django.db import models
from django.utils import timezone


class Matching(models.Model):
    STATUT_CHOICES = [
        ('propose', 'Proposé'),
        ('accepte', 'Accepté'),
        ('refuse',  'Refusé'),
        ('annule',  'Annulé'),
    ]

    trajet_conducteur = models.ForeignKey(
        'trajets.Trajet', on_delete=models.CASCADE,
        related_name='matchings_conducteur',
        help_text="Trajet de type OFFRE"
    )
    trajet_passager = models.ForeignKey(
        'trajets.Trajet', on_delete=models.CASCADE,
        related_name='matchings_passager',
        help_text="Trajet de type DEMANDE"
    )
    score         = models.FloatField(help_text="Score de pertinence 0-100")
    statut        = models.CharField(max_length=8, choices=STATUT_CHOICES, default='propose')
    date_matching = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'matching'
        unique_together = [('trajet_conducteur', 'trajet_passager')]
        ordering = ['-score', '-date_matching']
        verbose_name = 'Matching'
        verbose_name_plural = 'Matchings'

    def __str__(self):
        return (f"Match {self.id} | {self.trajet_conducteur.utilisateur.nom_complet}"
                f" ↔ {self.trajet_passager.utilisateur.nom_complet} | {self.score}%")

    @property
    def conducteur(self):
        return self.trajet_conducteur.utilisateur

    @property
    def passager(self):
        return self.trajet_passager.utilisateur
