"""
SHAREWAY — apps/accounts/views.py
"""
from rest_framework import generics, status, permissions
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework_simplejwt.tokens import RefreshToken

from .models import Utilisateur
from .serializers import (
    InscriptionSerializer, ConnexionSerializer,
    UtilisateurSerializer, CompletionProfilSerializer,
    ChangerMotDePasseSerializer,
)


# ── Utilitaire : générer les tokens JWT ───────────────────────
def get_tokens(user):
    refresh = RefreshToken.for_user(user)
    return {
        'refresh': str(refresh),
        'access':  str(refresh.access_token),
    }


# ── POST /api/auth/inscription/ ───────────────────────────────
class InscriptionView(generics.CreateAPIView):
    """Création d'un nouveau compte utilisateur."""
    serializer_class    = InscriptionSerializer
    permission_classes  = [permissions.AllowAny]

    def create(self, request, *args, **kwargs):
        serializer = self.get_serializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        user = serializer.save()
        return Response({
            'message': 'Compte créé avec succès.',
            'user':    UtilisateurSerializer(user).data,
            'tokens':  get_tokens(user),
        }, status=status.HTTP_201_CREATED)


# ── POST /api/auth/connexion/ ─────────────────────────────────
class ConnexionView(APIView):
    """Authentification et retour des tokens JWT."""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        serializer = ConnexionSerializer(data=request.data, context={'request': request})
        serializer.is_valid(raise_exception=True)
        user = serializer.validated_data['user']
        return Response({
            'message': 'Connexion réussie.',
            'user':    UtilisateurSerializer(user).data,
            'tokens':  get_tokens(user),
        })


# ── POST /api/auth/deconnexion/ ───────────────────────────────
class DeconnexionView(APIView):
    """Révocation du refresh token (blacklist)."""

    def post(self, request):
        try:
            token = RefreshToken(request.data.get('refresh'))
            token.blacklist()
        except Exception:
            pass
        return Response({'message': 'Déconnexion réussie.'})


# ── GET|PATCH /api/auth/profil/ ───────────────────────────────
class ProfilView(generics.RetrieveUpdateAPIView):
    """Lecture et modification du profil de l'utilisateur connecté."""
    serializer_class = UtilisateurSerializer

    def get_object(self):
        return self.request.user


# ── PATCH /api/auth/profil/completer/ ────────────────────────
class CompletionProfilView(generics.UpdateAPIView):
    """Étape post-inscription : photo, genre, rôle, véhicule."""
    serializer_class = CompletionProfilSerializer
    http_method_names = ['patch']

    def get_object(self):
        return self.request.user


# ── POST /api/auth/changer-mdp/ ───────────────────────────────
class ChangerMotDePasseView(APIView):
    """Changement du mot de passe depuis les paramètres."""

    def post(self, request):
        serializer = ChangerMotDePasseSerializer(
            data=request.data, context={'request': request}
        )
        serializer.is_valid(raise_exception=True)
        request.user.set_password(serializer.validated_data['nouveau_mdp'])
        request.user.save()
        return Response({'message': 'Mot de passe modifié avec succès.'})


# ── POST /api/auth/reinit-mdp/ ────────────────────────────────
class ReinitMotDePasseView(APIView):
    """Envoi d'un email de réinitialisation du mot de passe."""
    permission_classes = [permissions.AllowAny]

    def post(self, request):
        email = request.data.get('email', '').strip()
        # Sécurité : ne pas révéler si l'email existe
        try:
            user = Utilisateur.objects.get(email=email)
            # TODO: envoyer l'email avec un token sécurisé
            # send_password_reset_email(user)
        except Utilisateur.DoesNotExist:
            pass
        return Response({
            'message': 'Si cet email est enregistré, un lien de réinitialisation a été envoyé.'
        })
