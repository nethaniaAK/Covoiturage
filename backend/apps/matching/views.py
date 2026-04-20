"""
SHAREWAY — apps/matching/views.py
"""
from rest_framework import generics, status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from django.db.models import Q
from django.shortcuts import get_object_or_404

from .models import Matching
from .serializers import MatchingSerializer, MatchingActionSerializer
from .services import calculer_matchings_pour_trajet
from apps.trajets.models import Trajet
from apps.messagerie.models import Conversation


# ── GET /api/matching/                   ─────────────────────
# Liste des matchings de l'utilisateur connecté
class MesMatchingsView(generics.ListAPIView):
    """Retourne tous les matchings (proposés + acceptés) de l'utilisateur."""
    serializer_class = MatchingSerializer

    def get_queryset(self):
        user = self.request.user
        statut = self.request.query_params.get('statut')
        qs = Matching.objects.filter(
            Q(trajet_conducteur__utilisateur=user) |
            Q(trajet_passager__utilisateur=user)
        ).select_related(
            'trajet_conducteur__utilisateur',
            'trajet_passager__utilisateur',
        )
        if statut:
            qs = qs.filter(statut=statut)
        return qs


# ── GET /api/matching/<id>/              ─────────────────────
# Détail d'un matching
class MatchingDetailView(generics.RetrieveAPIView):
    serializer_class = MatchingSerializer

    def get_queryset(self):
        user = self.request.user
        return Matching.objects.filter(
            Q(trajet_conducteur__utilisateur=user) |
            Q(trajet_passager__utilisateur=user)
        )


# ── POST /api/matching/<id>/action/      ─────────────────────
# Accepter ou refuser un matching
class MatchingActionView(APIView):
    """
    Permet à l'un ou l'autre des participants d'accepter ou refuser un match.
    Si accepté → crée automatiquement une conversation entre les deux.
    """

    def post(self, request, pk):
        matching = get_object_or_404(
            Matching,
            pk=pk,
            **self._filtre_utilisateur(request.user),
        )

        serializer = MatchingActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        action = serializer.validated_data['action']

        if matching.statut not in ('propose',):
            return Response(
                {'detail': 'Ce matching a déjà été traité.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        matching.statut = action
        matching.save()

        # Créer la conversation si accepté
        if action == 'accepte':
            conversation, created = Conversation.objects.get_or_create(matching=matching)
            if created:
                # Notifier les deux parties
                self._notifier_acceptation(matching, request.user)

        return Response({
            'statut':  matching.statut,
            'message': 'Match accepté.' if action == 'accepte' else 'Match refusé.',
        })

    @staticmethod
    def _filtre_utilisateur(user):
        from django.db.models import Q
        return {
            # Django ne peut pas faire Q() dans get_object_or_404 directement,
            # on filtre donc via get_queryset
        }

    def get_object_or_404_safe(self, user, pk):
        return get_object_or_404(
            Matching.objects.filter(
                Q(trajet_conducteur__utilisateur=user) |
                Q(trajet_passager__utilisateur=user)
            ),
            pk=pk,
        )

    def post(self, request, pk):  # noqa: F811
        matching = self.get_object_or_404_safe(request.user, pk)

        serializer = MatchingActionSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        action = serializer.validated_data['action']

        if matching.statut != 'propose':
            return Response(
                {'detail': 'Ce matching a déjà été traité.'},
                status=status.HTTP_400_BAD_REQUEST,
            )

        matching.statut = action
        matching.save()

        if action == 'accepte':
            Conversation.objects.get_or_create(matching=matching)
            self._notifier_acceptation(matching, request.user)

        return Response({
            'statut':  matching.statut,
            'message': 'Match accepté ! Une conversation a été créée.'
                       if action == 'accepte' else 'Match refusé.',
        })

    @staticmethod
    def _notifier_acceptation(matching, acteur):
        from apps.notifications.models import Notification
        autre = (matching.passager
                 if acteur == matching.conducteur
                 else matching.conducteur)
        Notification.objects.create(
            utilisateur=autre,
            type_notif='match',
            contenu=f"{acteur.nom_complet} a accepté votre match ! Vous pouvez maintenant discuter.",
            lien=f"/api/matching/{matching.id}/",
        )


# ── POST /api/matching/calculer/         ─────────────────────
# Déclencher manuellement le matching pour un trajet
class CalculerMatchingView(APIView):
    """Lance le calcul de matching pour un trajet appartenant à l'utilisateur."""

    def post(self, request):
        trajet_id = request.data.get('trajet_id')
        if not trajet_id:
            return Response({'detail': 'trajet_id est requis.'}, status=400)

        trajet = get_object_or_404(
            Trajet, pk=trajet_id, utilisateur=request.user, statut='actif'
        )
        matchings = calculer_matchings_pour_trajet(trajet)
        return Response({
            'message':  f'{len(matchings)} nouveau(x) match(s) trouvé(s).',
            'matchings': MatchingSerializer(matchings, many=True).data,
        })
