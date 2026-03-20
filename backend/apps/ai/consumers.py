"""WebSocket consumers for AI and Gantt real-time updates."""
import json
from channels.generic.websocket import AsyncWebsocketConsumer
from channels.db import database_sync_to_async


class GanttConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for Gantt dashboard real-time updates."""
    
    async def connect(self):
        """Handle WebSocket connection."""
        self.tenant_id = self.scope['url_route']['kwargs']['tenant_id']
        self.room_group_name = f'gantt_{self.tenant_id}'
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
    
    async def disconnect(self, close_code):
        """Handle WebSocket disconnection."""
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def receive(self, text_data):
        """Receive message from WebSocket."""
        data = json.loads(text_data)
        message_type = data.get('type', 'unknown')
        
        # Handle different message types
        if message_type == 'ping':
            await self.send(text_data=json.dumps({
                'type': 'pong'
            }))
    
    async def job_update(self, event):
        """Send job update to WebSocket."""
        await self.send(text_data=json.dumps({
            'type': 'job_update',
            'job': event['job']
        }))
    
    async def bay_update(self, event):
        """Send bay update to WebSocket."""
        await self.send(text_data=json.dumps({
            'type': 'bay_update',
            'bay': event['bay']
        }))
    
    async def assignment_update(self, event):
        """Send assignment update to WebSocket."""
        await self.send(text_data=json.dumps({
            'type': 'assignment_update',
            'assignment': event['assignment']
        }))


class AIInsightConsumer(AsyncWebsocketConsumer):
    """WebSocket consumer for AI insights real-time notifications."""
    
    async def connect(self):
        """Handle WebSocket connection."""
        self.tenant_id = self.scope['url_route']['kwargs']['tenant_id']
        self.room_group_name = f'ai_insights_{self.tenant_id}'
        
        # Join room group
        await self.channel_layer.group_add(
            self.room_group_name,
            self.channel_name
        )
        
        await self.accept()
    
    async def disconnect(self, close_code):
        """Handle WebSocket disconnection."""
        # Leave room group
        await self.channel_layer.group_discard(
            self.room_group_name,
            self.channel_name
        )
    
    async def new_insight(self, event):
        """Send new insight notification."""
        await self.send(text_data=json.dumps({
            'type': 'new_insight',
            'insight': event['insight']
        }))
