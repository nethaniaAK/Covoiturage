from django.contrib import admin
from .models import Matching


@admin.register(Matching)
class MatchingAdmin(admin.ModelAdmin):
    list_display  = ['id', 'conducteur', 'passager', 'score', 'statut', 'date_matching']
    list_filter   = ['statut']
    search_fields = [
        'trajet_conducteur__utilisateur__nom',
        'trajet_passager__utilisateur__nom',
    ]
    ordering      = ['-score']
    readonly_fields = ['score', 'date_matching']
