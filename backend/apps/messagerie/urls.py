"""SHAREWAY — apps/messagerie/urls.py"""
from django.urls import path
from .views import (
    MesConversationsView,
    MessagesConversationView,
    EnvoyerMessageView,
    SupprimerMessageView,
)

urlpatterns = [
    path('conversations/',
         MesConversationsView.as_view(), name='mes_conversations'),
    path('conversations/<int:conv_id>/messages/',
         MessagesConversationView.as_view(), name='historique_messages'),
    path('conversations/<int:conv_id>/envoyer/',
         EnvoyerMessageView.as_view(), name='envoyer_message'),
    path('<int:pk>/',
         SupprimerMessageView.as_view(), name='supprimer_message'),
]
