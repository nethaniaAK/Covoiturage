from django.contrib import admin
from .models import Notification


@admin.register(Notification)
class NotificationAdmin(admin.ModelAdmin):
    list_display  = ['utilisateur', 'type_notif', 'contenu_court', 'lu', 'date_creation']
    list_filter   = ['type_notif', 'lu']
    search_fields = ['utilisateur__nom', 'contenu']
    readonly_fields = ['date_creation']
    actions = ['marquer_comme_lues']

    def contenu_court(self, obj):
        return obj.contenu[:70]
    contenu_court.short_description = 'Contenu'

    def marquer_comme_lues(self, request, queryset):
        nb = queryset.update(lu=True)
        self.message_user(request, f'{nb} notification(s) marquée(s) comme lues.')
    marquer_comme_lues.short_description = 'Marquer comme lues'
