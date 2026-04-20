"""
SHAREWAY — apps/trajets/serializers.py
"""
from rest_framework import serializers
from .models import Trajet
from apps.accounts.serializers import UtilisateurPublicSerializer


class TrajetSerializer(serializers.ModelSerializer):
    utilisateur = UtilisateurPublicSerializer(read_only=True)

    class Meta:
        model  = Trajet
        fields = '__all__'
        read_only_fields = ['id', 'utilisateur', 'statut', 'date_creation']


class TrajetCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Trajet
        fields = [
            'type_trajet', 'point_depart', 'point_arrivee',
            'lat_depart', 'lng_depart', 'lat_arrivee', 'lng_arrivee',
            'heure_depart', 'date_trajet', 'nb_places_dispo',
            'jours_semaine', 'commentaire',
        ]

    def create(self, validated_data):
        validated_data['utilisateur'] = self.context['request'].user
        return super().create(validated_data)
