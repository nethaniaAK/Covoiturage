from django.contrib import admin
from .models import Conversation, Message


@admin.register(Conversation)
class ConversationAdmin(admin.ModelAdmin):
    list_display   = ['id', 'matching', 'date_creation']
    filter_horizontal = ['participants']
    readonly_fields = ['date_creation']


@admin.register(Message)
class MessageAdmin(admin.ModelAdmin):
    list_display   = ['id', 'conversation', 'expediteur', 'contenu_court', 'horodatage', 'lu']
    list_filter    = ['lu']
    search_fields  = ['expediteur__nom', 'contenu']
    readonly_fields = ['horodatage']

    def contenu_court(self, obj):
        return obj.contenu[:60]
    contenu_court.short_description = 'Contenu'
