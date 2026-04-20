from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Utilisateur, Vehicule


@admin.register(Utilisateur)
class UtilisateurAdmin(UserAdmin):
    list_display  = ['email', 'nom_complet', 'telephone', 'role', 'is_active', 'date_inscription']
    list_filter   = ['role', 'sexe', 'is_active', 'is_staff']
    search_fields = ['email', 'nom', 'prenom', 'telephone']
    ordering      = ['-date_inscription']

    fieldsets = (
        (None, {'fields': ('email', 'password')}),
        ('Identité', {'fields': ('nom', 'prenom', 'telephone', 'sexe', 'photo')}),
        ('Trajet', {'fields': ('role', 'point_depart_habituel', 'latitude_depart', 'longitude_depart',
                               'horaire_depart_habituel', 'horaire_arrivee_habituel')}),
        ('Permissions', {'fields': ('is_active', 'is_staff', 'is_superuser', 'groups', 'user_permissions')}),
        ('Dates', {'fields': ('date_inscription', 'last_login')}),
    )
    add_fieldsets = (
        (None, {
            'classes': ('wide',),
            'fields':  ('email', 'nom', 'prenom', 'telephone', 'password1', 'password2'),
        }),
    )
    readonly_fields = ['date_inscription', 'last_login']


@admin.register(Vehicule)
class VehiculeAdmin(admin.ModelAdmin):
    list_display  = ['utilisateur', 'marque', 'modele', 'nb_places', 'immatriculation']
    search_fields = ['utilisateur__nom', 'marque', 'modele', 'immatriculation']
