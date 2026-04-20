"""
SHAREWAY — apps/accounts/models.py
Modèle utilisateur personnalisé + Véhicule
"""
from django.contrib.auth.models import AbstractBaseUser, BaseUserManager, PermissionsMixin
from django.db import models
from django.utils import timezone


class UtilisateurManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("L'adresse email est obligatoire.")
        email = self.normalize_email(email)
        user  = self.model(email=email, **extra_fields)
        user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff',     True)
        extra_fields.setdefault('is_superuser', True)
        return self.create_user(email, password, **extra_fields)


class Utilisateur(AbstractBaseUser, PermissionsMixin):
    SEXE_CHOICES = [
        ('H', 'Homme'),
        ('F', 'Femme'),
        ('A', 'Autre'),
    ]
    ROLE_CHOICES = [
        ('passager',    'Passager'),
        ('conducteur',  'Conducteur'),
        ('les_deux',    'Les deux'),
    ]

    # Identité
    nom      = models.CharField(max_length=100)
    prenom   = models.CharField(max_length=100)
    email    = models.EmailField(unique=True)
    telephone = models.CharField(max_length=20, unique=True)
    sexe     = models.CharField(max_length=1, choices=SEXE_CHOICES, blank=True)
    photo    = models.ImageField(upload_to='profils/', null=True, blank=True)

    # Rôle
    role = models.CharField(max_length=12, choices=ROLE_CHOICES, default='passager')

    # Trajet habituel
    point_depart_habituel  = models.CharField(max_length=255, blank=True)
    latitude_depart        = models.FloatField(null=True, blank=True)
    longitude_depart       = models.FloatField(null=True, blank=True)
    horaire_depart_habituel = models.TimeField(null=True, blank=True)
    horaire_arrivee_habituel = models.TimeField(null=True, blank=True)

    # Statut
    is_active   = models.BooleanField(default=True)
    is_staff    = models.BooleanField(default=False)
    date_inscription = models.DateTimeField(default=timezone.now)

    objects = UtilisateurManager()

    USERNAME_FIELD  = 'email'
    REQUIRED_FIELDS = ['nom', 'prenom', 'telephone']

    class Meta:
        db_table    = 'utilisateur'
        verbose_name = 'Utilisateur'
        verbose_name_plural = 'Utilisateurs'
        ordering = ['-date_inscription']

    def __str__(self):
        return f"{self.prenom} {self.nom} <{self.email}>"

    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"


class Vehicule(models.Model):
    utilisateur  = models.OneToOneField(
        Utilisateur, on_delete=models.CASCADE, related_name='vehicule'
    )
    marque       = models.CharField(max_length=60)
    modele       = models.CharField(max_length=60)
    couleur      = models.CharField(max_length=40, blank=True)
    immatriculation = models.CharField(max_length=20, blank=True)
    nb_places    = models.PositiveSmallIntegerField(default=3)

    class Meta:
        db_table = 'vehicule'

    def __str__(self):
        return f"{self.marque} {self.modele} ({self.utilisateur.nom_complet})"
