from django.contrib import admin
from .models import Trajet

@admin.register(Trajet)
class TrajetAdmin(admin.ModelAdmin):
    list_display  = ['id', 'utilisateur', 'type_trajet', 'point_depart', 'point_arrivee', 'heure_depart', 'date_trajet', 'statut']
    list_filter   = ['type_trajet', 'statut', 'date_trajet']
    search_fields = ['utilisateur__nom', 'point_depart', 'point_arrivee']
    readonly_fields = ['date_creation']
    ordering = ['-date_creation']
