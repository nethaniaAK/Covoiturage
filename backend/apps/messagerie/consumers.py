"""
SHAREWAY — apps/messagerie/consumers.py
WebSocket Consumer (Django Channels)

Connexion : ws://localhost:8000/ws/chat/<conversation_id>/
Headers   : Authorization: Bearer <access_token>
"""
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async
from django.contrib.auth import get_user_model
from rest_framework_simplejwt.tokens import AccessToken
from rest_framework_simplejwt.exceptions import TokenError

User = get_user_model()


class ChatConsumer(AsyncWebsocketConsumer):

    # ── Connexion ────────────────────────────────────────────
    async def connect(self):
        self.conv_id    = self.scope['url_route']['kwargs']['conv_id']
        self.room_group = f'chat_{self.conv_id}'

        # Authentification via token JWT dans les headers ou query params
        user = await self._authenticate()
        if user is None:
            await self.close(code=4001)
            return

        # Vérifier que l'utilisateur est bien participant de la conversation
        if not await self._est_participant(user, self.conv_id):
            await self.close(code=4003)
            return

        self.user = user
        await self.channel_layer.group_add(self.room_group, self.channel_name)
        await self.accept()

        # Signaler la présence (optionnel)
        await self.channel_layer.group_send(self.room_group, {
            'type':    'user_presence',
            'user_id': user.pk,
            'statut':  'connecte',
        })

    # ── Déconnexion ──────────────────────────────────────────
    async def disconnect(self, close_code):
        if hasattr(self, 'room_group'):
            await self.channel_layer.group_discard(self.room_group, self.channel_name)

    # ── Réception d'un message WS ────────────────────────────
    async def receive(self, text_data):
        try:
            data = json.loads(text_data)
        except json.JSONDecodeError:
            return

        type_msg = data.get('type', 'message')

        if type_msg == 'message':
            contenu = data.get('contenu', '').strip()
            if not contenu:
                return

            # Persistance en base
            message = await self._sauvegarder_message(self.conv_id, self.user, contenu)

            # Diffuser à tous les membres du groupe
            await self.channel_layer.group_send(self.room_group, {
                'type':          'chat_message',
                'message_id':    message.pk,
                'contenu':       message.contenu,
                'expediteur_id': self.user.pk,
                'expediteur':    self.user.nom_complet,
                'horodatage':    message.horodatage.isoformat(),
            })

        elif type_msg == 'typing':
            # Indicateur "En train d'écrire…"
            await self.channel_layer.group_send(self.room_group, {
                'type':    'typing_indicator',
                'user_id': self.user.pk,
                'nom':     self.user.prenom,
                'actif':   data.get('actif', True),
            })

    # ── Handlers d'événements de groupe ─────────────────────
    async def chat_message(self, event):
        await self.send(text_data=json.dumps({
            'type':          'message',
            'message_id':    event['message_id'],
            'contenu':       event['contenu'],
            'expediteur_id': event['expediteur_id'],
            'expediteur':    event['expediteur'],
            'horodatage':    event['horodatage'],
        }))

    async def typing_indicator(self, event):
        if event['user_id'] != self.user.pk:
            await self.send(text_data=json.dumps({
                'type':  'typing',
                'nom':   event['nom'],
                'actif': event['actif'],
            }))

    async def user_presence(self, event):
        if event['user_id'] != self.user.pk:
            await self.send(text_data=json.dumps({
                'type':    'presence',
                'user_id': event['user_id'],
                'statut':  event['statut'],
            }))

    # ── Helpers DB (synchrones appelés de façon async) ──────
    @database_sync_to_async
    def _sauvegarder_message(self, conv_id, user, contenu):
        from .models import Conversation, Message
        conv = Conversation.objects.get(pk=conv_id)
        return Message.objects.create(
            conversation=conv,
            expediteur=user,
            contenu=contenu,
        )

    @database_sync_to_async
    def _est_participant(self, user, conv_id):
        from .models import Conversation
        return Conversation.objects.filter(
            pk=conv_id, participants=user
        ).exists()

    @database_sync_to_async
    def _authenticate(self):
        """Extrait et valide le token JWT depuis les query params ou les headers."""
        query_string = self.scope.get('query_string', b'').decode()
        token_str = None

        # 1. Query param : ws://.../?token=<jwt>
        for part in query_string.split('&'):
            if part.startswith('token='):
                token_str = part.split('=', 1)[1]
                break

        # 2. Header Authorization (si middleware configuré)
        if not token_str:
            headers = dict(self.scope.get('headers', []))
            auth = headers.get(b'authorization', b'').decode()
            if auth.startswith('Bearer '):
                token_str = auth.split(' ', 1)[1]

        if not token_str:
            return None

        try:
            token = AccessToken(token_str)
            return User.objects.get(pk=token['user_id'])
        except (TokenError, User.DoesNotExist):
            return None
