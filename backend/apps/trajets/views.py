"""
SHAREWAY — apps/trajets/views.py
"""
from rest_framework import generics, permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView
from django.shortcuts import get_object_or_404
from .models import Trajet
from .serializers import TrajetSerializer, TrajetCreateSerializer


# ── GET  /api/trajets/          → liste publique (trajets actifs) ──
# ── POST /api/trajets/          → créer un trajet ──────────────────
class TrajetListCreateView(generics.ListCreateAPIView):

    def get_queryset(self):
        qs = Trajet.objects.filter(statut='actif').select_related('utilisateur')
        # Filtres optionnels
        type_t = self.request.query_params.get('type')
        date   = self.request.query_params.get('date')
        if type_t: qs = qs.filter(type_trajet=type_t)
        if date:   qs = qs.filter(date_trajet=date)
        return qs

    def get_serializer_class(self):
        if self.request.method == 'POST':
            return TrajetCreateSerializer
        return TrajetSerializer

    def create(self, request, *args, **kwargs):
        serializer = TrajetCreateSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        trajet = serializer.save()
        # Déclencher le matching en arrière-plan
        from apps.matching.services import calculer_matchings_pour_trajet
        calculer_matchings_pour_trajet(trajet)
        return Response(TrajetSerializer(trajet).data, status=status.HTTP_201_CREATED)


# ── GET|PATCH|DELETE /api/trajets/<id>/ ───────────────────────────
class TrajetDetailView(generics.RetrieveUpdateDestroyAPIView):
    queryset         = Trajet.objects.all()
    serializer_class = TrajetSerializer

    def get_permissions(self):
        if self.request.method == 'GET':
            return [permissions.IsAuthenticated()]
        return [permissions.IsAuthenticated()]

    def perform_destroy(self, instance):
        # Annulation plutôt que suppression physique
        instance.statut = 'annule'
        instance.save()


# ── GET /api/trajets/mes-trajets/ ─────────────────────────────────
class MesTrajetsView(generics.ListAPIView):
    serializer_class = TrajetSerializer

    def get_queryset(self):
        return Trajet.objects.filter(
            utilisateur=self.request.user
        ).select_related('utilisateur').order_by('-date_creation')
