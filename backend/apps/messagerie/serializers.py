"""
SHAREWAY — apps/messagerie/serializers.py
"""
from rest_framework import serializers
from .models import Conversation, Message
from apps.accounts.serializers import UtilisateurPublicSerializer


class MessageSerializer(serializers.ModelSerializer):
    expediteur = UtilisateurPublicSerializer(read_only=True)

    class Meta:
        model  = Message
        fields = ['id', 'conversation', 'expediteur', 'contenu', 'horodatage', 'lu']
        read_only_fields = ['id', 'expediteur', 'horodatage', 'lu']


class MessageCreateSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Message
        fields = ['contenu']

    def create(self, validated_data):
        validated_data['expediteur']    = self.context['request'].user
        validated_data['conversation']  = self.context['conversation']
        return super().create(validated_data)


class ConversationSerializer(serializers.ModelSerializer):
    participants   = UtilisateurPublicSerializer(many=True, read_only=True)
    dernier_message = MessageSerializer(read_only=True)
    nb_non_lus     = serializers.SerializerMethodField()

    class Meta:
        model  = Conversation
        fields = ['id', 'matching', 'participants', 'dernier_message', 'nb_non_lus', 'date_creation']

    def get_nb_non_lus(self, obj):
        user = self.context['request'].user
        return obj.messages.filter(lu=False).exclude(expediteur=user).count()
