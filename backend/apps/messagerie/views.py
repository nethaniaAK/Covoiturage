"""
SHAREWAY — apps/messagerie/views.py
"""
from rest_framework import generics, status, permissions
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404

from .models import Conversation, Message
from .serializers import (
    ConversationSerializer, MessageSerializer, MessageCreateSerializer
)


# ── GET /api/messages/conversations/     ─────────────────────
class MesConversationsView(generics.ListAPIView):
    """Liste toutes les conversations de l'utilisateur connecté."""
    serializer_class = ConversationSerializer

    def get_queryset(self):
        return (Conversation.objects
                .filter(participants=self.request.user)
                .prefetch_related('participants', 'messages')
                .order_by('-date_creation'))

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['request'] = self.request
        return ctx


# ── GET /api/messages/conversations/<id>/messages/  ──────────
class MessagesConversationView(generics.ListAPIView):
    """Historique complet d'une conversation (accès réservé aux participants)."""
    serializer_class = MessageSerializer

    def get_queryset(self):
        conv = get_object_or_404(
            Conversation,
            pk=self.kwargs['conv_id'],
            participants=self.request.user,
        )
        # Marquer les messages non lus comme lus
        conv.messages.filter(lu=False).exclude(
            expediteur=self.request.user
        ).update(lu=True)
        return conv.messages.select_related('expediteur').all()


# ── POST /api/messages/conversations/<id>/envoyer/  ──────────
class EnvoyerMessageView(generics.CreateAPIView):
    """Envoie un message dans une conversation."""
    serializer_class = MessageCreateSerializer

    def get_serializer_context(self):
        ctx = super().get_serializer_context()
        ctx['conversation'] = get_object_or_404(
            Conversation,
            pk=self.kwargs['conv_id'],
            participants=self.request.user,
        )
        return ctx

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        message = serializer.save()

        # Notifier le destinataire
        conv = serializer.context['conversation']
        destinataire = conv.participants.exclude(pk=request.user.pk).first()
        if destinataire:
            from apps.notifications.models import Notification
            Notification.objects.create(
                utilisateur=destinataire,
                type_notif='message',
                contenu=f"Nouveau message de {request.user.nom_complet} : {message.contenu[:80]}",
                lien=f"/api/messages/conversations/{conv.id}/",
            )

        return Response(
            MessageSerializer(message).data,
            status=status.HTTP_201_CREATED,
        )


# ── DELETE /api/messages/<id>/           ─────────────────────
class SupprimerMessageView(generics.DestroyAPIView):
    """Suppression d'un message par son expéditeur (dans les 5 minutes)."""
    serializer_class = MessageSerializer

    def get_queryset(self):
        return Message.objects.filter(expediteur=self.request.user)

    def perform_destroy(self, instance):
        from django.utils import timezone
        from datetime import timedelta
        delai = timezone.now() - instance.horodatage
        if delai.total_seconds() > 300:
            from rest_framework.exceptions import PermissionDenied
            raise PermissionDenied("Impossible de supprimer un message après 5 minutes.")
        instance.delete()
