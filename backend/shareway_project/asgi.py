"""
SHAREWAY — ASGI (Django Channels + WebSocket)
"""
import os
from django.core.asgi import get_asgi_application
from channels.routing import ProtocolTypeRouter, URLRouter
from channels.auth import AuthMiddlewareStack
import apps.messagerie.routing as msg_routing

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'shareway_project.settings')

application = ProtocolTypeRouter({
    'http':      get_asgi_application(),
    'websocket': AuthMiddlewareStack(
        URLRouter(msg_routing.websocket_urlpatterns)
    ),
})
