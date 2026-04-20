"""SHAREWAY — apps/matching/urls.py"""
from django.urls import path
from .views import MesMatchingsView, MatchingDetailView, MatchingActionView, CalculerMatchingView

urlpatterns = [
    path('',                 MesMatchingsView.as_view(),    name='mes_matchings'),
    path('<int:pk>/',        MatchingDetailView.as_view(),  name='matching_detail'),
    path('<int:pk>/action/', MatchingActionView.as_view(),  name='matching_action'),
    path('calculer/',        CalculerMatchingView.as_view(),name='calculer_matching'),
]
