"""
SHAREWAY — apps/notifications/serializers.py
"""
from rest_framework import serializers
from .models import Notification


class NotificationSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Notification
        fields = ['id', 'type_notif', 'contenu', 'lien', 'lu', 'date_creation']
        read_only_fields = ['id', 'type_notif', 'contenu', 'lien', 'date_creation']
