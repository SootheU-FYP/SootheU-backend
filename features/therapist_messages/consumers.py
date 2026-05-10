from __future__ import annotations

from urllib.parse import parse_qs

from channels.db import database_sync_to_async
from channels.generic.websocket import AsyncJsonWebsocketConsumer

from .services import TherapistMessagingService


class ChatConsumer(AsyncJsonWebsocketConsumer):
    async def connect(self):
        user = self.scope.get("user")
        if not user or not user.is_authenticated:
            await self.close(code=4401)
            return

        self.conversation_id = int(self.scope["url_route"]["kwargs"]["conversation_id"])
        token = self._extract_token()
        if not token:
            await self.close(code=4403)
            return
        token_ok = await self._validate_token(token, self.conversation_id, user)
        if not token_ok:
            await self.close(code=4403)
            return
        allowed = await self._user_can_access(self.conversation_id, user)
        if not allowed:
            await self.close(code=4403)
            return

        self.group_name = f"conversation_{self.conversation_id}"
        await self.channel_layer.group_add(self.group_name, self.channel_name)
        await self.accept()

    async def disconnect(self, close_code):
        if getattr(self, "group_name", None):
            await self.channel_layer.group_discard(self.group_name, self.channel_name)

    async def receive_json(self, content, **kwargs):
        event_type = content.get("type")
        user = self.scope["user"]
        if event_type == "new_message":
            data = await self._send_message(user, content)
            await self.send_json(data)
            return
        if event_type == "messages_read":
            data = await self._mark_read(user)
            await self.send_json(data)
            return
        if event_type == "typing_indicator":
            await self.channel_layer.group_send(
                self.group_name,
                {
                    "type": "chat.event",
                    "payload": {
                        "type": "typing_indicator",
                        "conversation_id": self.conversation_id,
                        "user_id": user.id,
                        "is_typing": bool(content.get("is_typing", True)),
                    },
                },
            )
            return
        await self.send_json({"error": "Unsupported event type."})

    async def chat_event(self, event):
        await self.send_json(event["payload"])

    def _extract_token(self):
        query_string = (self.scope.get("query_string") or b"").decode()
        params = parse_qs(query_string)
        tokens = params.get("token", [])
        return tokens[0] if tokens else None

    @database_sync_to_async
    def _user_can_access(self, conversation_id, user):
        try:
            TherapistMessagingService._get_conversation_for_actor(
                conversation_id=conversation_id,
                actor_user=user,
            )
        except Exception:
            return False
        return True

    @database_sync_to_async
    def _validate_token(self, token, conversation_id, user):
        return TherapistMessagingService.validate_websocket_token(
            token=token,
            conversation_id=conversation_id,
            user=user,
        )

    @database_sync_to_async
    def _send_message(self, user, content):
        return TherapistMessagingService.send_message(
            sender_user=user,
            conversation_id=self.conversation_id,
            text=content.get("text", "") or "",
            attachment_url=content.get("attachment_url", "") or "",
        )

    @database_sync_to_async
    def _mark_read(self, user):
        conversation = TherapistMessagingService._get_conversation_for_actor(
            conversation_id=self.conversation_id,
            actor_user=user,
        )
        updated = TherapistMessagingService.mark_messages_as_read(
            conversation=conversation,
            user=user,
        )
        unread_count = conversation.messages.filter(is_read=False).exclude(sender=user).count()
        return {
            "type": "messages_read",
            "conversation_id": conversation.id,
            "updated": updated,
            "unread_count": unread_count,
        }
