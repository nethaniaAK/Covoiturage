"""
SHAREWAY — apps/notifications/views.py
"""
from rest_framework import generics, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404

from .models import Notification
from .serializers import NotificationSerializer


# ── GET /api/notifications/              ─────────────────────
class MesNotificationsView(generics.ListAPIView):
    """
    Liste des notifications de l'utilisateur connecté.
    Paramètre optionnel : ?non_lues=1 pour filtrer les non lues.
    """
    serializer_class = NotificationSerializer

    def get_queryset(self):
        qs = Notification.objects.filter(utilisateur=self.request.user)
        if self.request.query_params.get('non_lues') == '1':
            qs = qs.filter(lu=False)
        return qs


# ── GET /api/notifications/compteur/     ─────────────────────
class CompteurNotificationsView(APIView):
    """Retourne le nombre de notifications non lues (pour le badge UI)."""

    def get(self, request):
        nb = Notification.objects.filter(
            utilisateur=request.user, lu=False
        ).count()
        return Response({'non_lues': nb})


# ── POST /api/notifications/<id>/lire/   ─────────────────────
class MarquerLuView(APIView):
    """Marque une notification comme lue."""

    def post(self, request, pk):
        notif = get_object_or_404(Notification, pk=pk, utilisateur=request.user)
        notif.lu = True
        notif.save()
        return Response({'statut': 'lu'})


# ── POST /api/notifications/tout-lire/   ─────────────────────
class ToutMarquerLuView(APIView):
    """Marque toutes les notifications comme lues."""

    def post(self, request):
        nb = Notification.objects.filter(
            utilisateur=request.user, lu=False
        ).update(lu=True)
        return Response({'marquees': nb})
