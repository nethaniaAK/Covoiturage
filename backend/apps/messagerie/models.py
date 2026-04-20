"""
SHAREWAY — apps/messagerie/models.py
"""
from django.db import models
from django.conf import settings
from django.utils import timezone


class Conversation(models.Model):
    """
    Une conversation est créée automatiquement lors de l'acceptation
    d'un matching. Elle relie deux utilisateurs (conducteur ↔ passager).
    """
    matching      = models.OneToOneField(
        'matching.Matching', on_delete=models.CASCADE,
        related_name='conversation', null=True, blank=True,
    )
    participants  = models.ManyToManyField(
        settings.AUTH_USER_MODEL, related_name='conversations',
    )
    date_creation = models.DateTimeField(default=timezone.now)

    class Meta:
        db_table = 'conversation'
        ordering = ['-date_creation']
        verbose_name = 'Conversation'
        verbose_name_plural = 'Conversations'

    def __str__(self):
        noms = ', '.join(p.nom_complet for p in self.participants.all()[:2])
        return f"Conv #{self.id} — {noms}"

    @property
    def dernier_message(self):
        return self.messages.order_by('-horodatage').first()

    def ajouter_participants_depuis_matching(self):
        """Ajoute conducteur et passager comme participants."""
        if self.matching:
            self.participants.add(
                self.matching.conducteur,
                self.matching.passager,
            )


class Message(models.Model):
    """Message texte envoyé dans une conversation."""
    conversation  = models.ForeignKey(
        Conversation, on_delete=models.CASCADE, related_name='messages'
    )
    expediteur    = models.ForeignKey(
        settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='messages_envoyes'
    )
    contenu       = models.TextField()
    horodatage    = models.DateTimeField(default=timezone.now)
    lu            = models.BooleanField(default=False)

    class Meta:
        db_table = 'message'
        ordering = ['horodatage']
        verbose_name = 'Message'
        verbose_name_plural = 'Messages'

    def __str__(self):
        return f"[Conv#{self.conversation_id}] {self.expediteur.nom_complet}: {self.contenu[:50]}"
