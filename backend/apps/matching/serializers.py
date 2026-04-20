"""
SHAREWAY — apps/matching/serializers.py
"""
from rest_framework import serializers
from .models import Matching
from apps.trajets.serializers import TrajetSerializer
from apps.accounts.serializers import UtilisateurPublicSerializer


class MatchingSerializer(serializers.ModelSerializer):
    trajet_conducteur = TrajetSerializer(read_only=True)
    trajet_passager   = TrajetSerializer(read_only=True)
    conducteur        = UtilisateurPublicSerializer(read_only=True)
    passager          = UtilisateurPublicSerializer(read_only=True)

    class Meta:
        model  = Matching
        fields = [
            'id', 'trajet_conducteur', 'trajet_passager',
            'conducteur', 'passager',
            'score', 'statut', 'date_matching',
        ]
        read_only_fields = ['id', 'score', 'date_matching']


class MatchingActionSerializer(serializers.Serializer):
    """Sérialiseur pour accepter ou refuser un matching."""
    action = serializers.ChoiceField(choices=['accepte', 'refuse'])
