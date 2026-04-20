"""SHAREWAY — apps/trajets/urls.py"""
from django.urls import path
from .views import TrajetListCreateView, TrajetDetailView, MesTrajetsView

urlpatterns = [
    path('',              TrajetListCreateView.as_view(), name='trajets_list'),
    path('<int:pk>/',     TrajetDetailView.as_view(),     name='trajet_detail'),
    path('mes-trajets/',  MesTrajetsView.as_view(),       name='mes_trajets'),
]
