"""
SHAREWAY — apps/accounts/urls.py
"""
from django.urls import path
from rest_framework_simplejwt.views import TokenRefreshView
from .views import (
    InscriptionView, ConnexionView, DeconnexionView,
    ProfilView, CompletionProfilView,
    ChangerMotDePasseView, ReinitMotDePasseView,
)

urlpatterns = [
    path('inscription/',         InscriptionView.as_view(),       name='inscription'),
    path('connexion/',           ConnexionView.as_view(),          name='connexion'),
    path('deconnexion/',         DeconnexionView.as_view(),        name='deconnexion'),
    path('token/refresh/',       TokenRefreshView.as_view(),       name='token_refresh'),
    path('profil/',              ProfilView.as_view(),             name='profil'),
    path('profil/completer/',    CompletionProfilView.as_view(),   name='completer_profil'),
    path('changer-mdp/',         ChangerMotDePasseView.as_view(),  name='changer_mdp'),
    path('reinit-mdp/',          ReinitMotDePasseView.as_view(),   name='reinit_mdp'),
]
