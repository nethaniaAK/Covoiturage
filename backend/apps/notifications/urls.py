"""SHAREWAY — apps/notifications/urls.py"""
from django.urls import path
from .views import (
    MesNotificationsView, CompteurNotificationsView,
    MarquerLuView, ToutMarquerLuView,
)

urlpatterns = [
    path('',            MesNotificationsView.as_view(),      name='mes_notifications'),
    path('compteur/',   CompteurNotificationsView.as_view(),  name='compteur_notifs'),
    path('tout-lire/',  ToutMarquerLuView.as_view(),          name='tout_marquer_lu'),
    path('<int:pk>/lire/', MarquerLuView.as_view(),           name='marquer_lu'),
]
