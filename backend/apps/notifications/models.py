"""
SHAREWAY — apps/notifications/models.py
"""
from django.db import models
from django.conf import settings
from django.utils import timezone


class Notification(models.Model):
    TYPE_CHOICES = [
        ('match',   'Nouveau matching'),
        ('message', 'Nouveau message'),
        ('trajet',  'Info trajet'),
        ('systeme', 'Système'),
    ]

    utilisateur  = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE,
        related_name='notifications',
    )
    type_notif   = models.CharField(max_length=10, choices=TYPE_CHOICES, default='systeme')
    contenu      = models.TextField()
    lien         = models.CharField(max_length=255, blank=True)
    lu           = models.BooleanField(default=False)
    date_creation = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'notification'
        ordering = ['-date_creation']
        verbose_name = 'Notification'
        verbose_name_plural = 'Notifications'

    def __str__(self):
        return f"[{self.type_notif}] {self.utilisateur.nom_complet}: {self.contenu[:60]}"
