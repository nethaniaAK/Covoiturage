"""
SHAREWAY — apps/accounts/serializers.py
"""
from rest_framework import serializers
from django.contrib.auth import authenticate
from django.contrib.auth.password_validation import validate_password
from .models import Utilisateur, Vehicule


# ── Véhicule ──────────────────────────────────────────────────
class VehiculeSerializer(serializers.ModelSerializer):
    class Meta:
        model  = Vehicule
        fields = ['id', 'marque', 'modele', 'couleur', 'immatriculation', 'nb_places']


# ── Profil public (lecture seule, utilisé dans le matching) ───
class UtilisateurPublicSerializer(serializers.ModelSerializer):
    nom_complet = serializers.ReadOnlyField()
    vehicule    = VehiculeSerializer(read_only=True)

    class Meta:
        model  = Utilisateur
        fields = [
            'id', 'nom_complet', 'prenom', 'nom', 'photo',
            'role', 'point_depart_habituel',
            'latitude_depart', 'longitude_depart',
            'vehicule',
        ]


# ── Profil complet (propriétaire connecté) ────────────────────
class UtilisateurSerializer(serializers.ModelSerializer):
    nom_complet = serializers.ReadOnlyField()
    vehicule    = VehiculeSerializer(read_only=True)

    class Meta:
        model  = Utilisateur
        fields = [
            'id', 'nom', 'prenom', 'nom_complet', 'email', 'telephone',
            'sexe', 'photo', 'role',
            'point_depart_habituel', 'latitude_depart', 'longitude_depart',
            'horaire_depart_habituel', 'horaire_arrivee_habituel',
            'date_inscription', 'vehicule',
        ]
        read_only_fields = ['id', 'email', 'date_inscription']


# ── Inscription ────────────────────────────────────────────────
class InscriptionSerializer(serializers.ModelSerializer):
    password  = serializers.CharField(write_only=True, validators=[validate_password])
    password2 = serializers.CharField(write_only=True, label='Confirmer le mot de passe')

    class Meta:
        model  = Utilisateur
        fields = ['nom', 'prenom', 'email', 'telephone', 'password', 'password2']

    def validate(self, attrs):
        if attrs['password'] != attrs.pop('password2'):
            raise serializers.ValidationError({'password': 'Les mots de passe ne correspondent pas.'})
        return attrs

    def validate_email(self, value):
        if Utilisateur.objects.filter(email=value).exists():
            raise serializers.ValidationError("Cette adresse email est déjà utilisée.")
        return value

    def validate_telephone(self, value):
        if Utilisateur.objects.filter(telephone=value).exists():
            raise serializers.ValidationError("Ce numéro de téléphone est déjà utilisé.")
        return value

    def create(self, validated_data):
        return Utilisateur.objects.create_user(**validated_data)


# ── Connexion ──────────────────────────────────────────────────
class ConnexionSerializer(serializers.Serializer):
    email    = serializers.EmailField()
    password = serializers.CharField(write_only=True)

    def validate(self, attrs):
        user = authenticate(
            request=self.context.get('request'),
            username=attrs['email'],
            password=attrs['password'],
        )
        if not user:
            raise serializers.ValidationError('Identifiants invalides.')
        if not user.is_active:
            raise serializers.ValidationError('Ce compte a été désactivé.')
        attrs['user'] = user
        return attrs


# ── Complétion profil ──────────────────────────────────────────
class CompletionProfilSerializer(serializers.ModelSerializer):
    vehicule = VehiculeSerializer(required=False)

    class Meta:
        model  = Utilisateur
        fields = [
            'sexe', 'photo', 'role',
            'point_depart_habituel', 'latitude_depart', 'longitude_depart',
            'horaire_depart_habituel', 'horaire_arrivee_habituel',
            'vehicule',
        ]

    def update(self, instance, validated_data):
        vehicule_data = validated_data.pop('vehicule', None)
        for attr, val in validated_data.items():
            setattr(instance, attr, val)
        instance.save()
        # Créer / mettre à jour le véhicule si conducteur
        if vehicule_data and instance.role in ('conducteur', 'les_deux'):
            Vehicule.objects.update_or_create(
                utilisateur=instance,
                defaults=vehicule_data,
            )
        return instance


# ── Changement de mot de passe ─────────────────────────────────
class ChangerMotDePasseSerializer(serializers.Serializer):
    ancien_mdp  = serializers.CharField(write_only=True)
    nouveau_mdp = serializers.CharField(write_only=True, validators=[validate_password])
    confirm_mdp = serializers.CharField(write_only=True)

    def validate(self, attrs):
        if attrs['nouveau_mdp'] != attrs['confirm_mdp']:
            raise serializers.ValidationError({'nouveau_mdp': 'Les mots de passe ne correspondent pas.'})
        return attrs

    def validate_ancien_mdp(self, value):
        user = self.context['request'].user
        if not user.check_password(value):
            raise serializers.ValidationError("Mot de passe actuel incorrect.")
        return value
