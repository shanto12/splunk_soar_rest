"""
Conversation management for multi-turn AI debugging sessions.
Stores conversation history and tracks cumulative costs.
"""

import json
import os
from datetime import datetime
from typing import Dict, List, Optional
import uuid

class ConversationManager:
    """Manage conversation history and context."""
    
    def __init__(self, storage_dir: str = "conversations"):
        """
        Initialize conversation manager.
        
        Args:
            storage_dir (str): Directory to store conversation files.
        """
        self.storage_dir = storage_dir
        os.makedirs(storage_dir, exist_ok=True)
    
    def create_conversation(self, title: Optional[str] = None) -> str:
        """
        Create a new conversation.
        
        Args:
            title (str, optional): Conversation title. Auto-generated if None.
        
        Returns:
            str: Conversation ID.
        """
        conv_id = f"conv_{uuid.uuid4().hex[:12]}"
        
        conversation = {
            'id': conv_id,
            'title': title or "New Conversation",
            'created_at': datetime.utcnow().isoformat() + 'Z',
            'updated_at': datetime.utcnow().isoformat() + 'Z',
            'messages': [],
            'total_tokens': 0,
            'total_cost': 0.0,
            'containers_analyzed': []
        }
        
        self._save_conversation(conv_id, conversation)
        return conv_id
    
    def get_conversation(self, conv_id: str) -> Optional[Dict]:
        """
        Get conversation by ID.
        
        Args:
            conv_id (str): Conversation ID.
        
        Returns:
            Dict: Conversation data, or None if not found.
        """
        filepath = os.path.join(self.storage_dir, f"{conv_id}.json")
        
        if not os.path.exists(filepath):
            return None
        
        with open(filepath, 'r', encoding='utf-8') as f:
            return json.load(f)
    
    def list_conversations(self, limit: int = 50) -> List[Dict]:
        """
        List all conversations.
        
        Args:
            limit (int): Maximum number of conversations to return.
        
        Returns:
            List[Dict]: List of conversation summaries.
        """
        conversations = []
        
        for filename in os.listdir(self.storage_dir):
            if filename.endswith('.json'):
                filepath = os.path.join(self.storage_dir, filename)
                with open(filepath, 'r', encoding='utf-8') as f:
                    conv = json.load(f)
                    total_cost = conv.get('total_cost', 0.0)
                    conversations.append({
                        'id': conv['id'],
                        'title': conv['title'],
                        'created_at': conv['created_at'],
                        'updated_at': conv['updated_at'],
                        'message_count': len(conv['messages']),
                        'total_cost': total_cost,
                        'formatted_total_cost': self._format_cost(total_cost),
                        'containers': conv.get('containers_analyzed', [])
                    })
        
        # Sort by updated_at (most recent first)
        conversations.sort(key=lambda x: x['updated_at'], reverse=True)
        
        return conversations[:limit]
    
    def _format_cost(self, cost: float) -> str:
        """Format cost for display."""
        if cost < 0.01:
            return f"${cost:.6f}"
        elif cost < 1.00:
            return f"${cost:.4f}"
        else:
            return f"${cost:.2f}"
    
    def add_message(
        self, 
        conv_id: str, 
        role: str, 
        content: str,
        metadata: Optional[Dict] = None
    ) -> bool:
        """
        Add a message to conversation.
        
        Args:
            conv_id (str): Conversation ID.
            role (str): Message role ('user' or 'assistant').
            content (str): Message content.
            metadata (Dict, optional): Additional metadata (tokens, cost, etc.).
        
        Returns:
            bool: True if successful, False otherwise.
        """
        conversation = self.get_conversation(conv_id)
        
        if not conversation:
            return False
        
        message = {
            'role': role,
            'content': content,
            'timestamp': datetime.utcnow().isoformat() + 'Z'
        }
        
        if metadata:
            message.update(metadata)
            
            # Update conversation totals
            if 'tokens' in metadata:
                total = metadata['tokens'].get('input', 0) + metadata['tokens'].get('output', 0)
                conversation['total_tokens'] += total
            
            if 'cost' in metadata:
                conversation['total_cost'] += metadata['cost']
            
            if 'container_id' in metadata:
                container_id = metadata['container_id']
                if container_id not in conversation.get('containers_analyzed', []):
                    if 'containers_analyzed' not in conversation:
                        conversation['containers_analyzed'] = []
                    conversation['containers_analyzed'].append(container_id)
        
        conversation['messages'].append(message)
        conversation['updated_at'] = datetime.utcnow().isoformat() + 'Z'
        
        # Auto-generate title from first user message
        if len(conversation['messages']) == 1 and role == 'user':
            conversation['title'] = self._generate_title(content, metadata)
        
        self._save_conversation(conv_id, conversation)
        return True
    
    def get_context(self, conv_id: str, max_messages: int = 10) -> List[Dict]:
        """
        Get recent conversation context.
        
        Args:
            conv_id (str): Conversation ID.
            max_messages (int): Maximum number of messages to include.
        
        Returns:
            List[Dict]: Recent messages for context.
        """
        conversation = self.get_conversation(conv_id)
        
        if not conversation:
            return []
        
        messages = conversation['messages'][-max_messages:]
        
        # Format for AI context
        context = []
        for msg in messages:
            context.append({
                'role': msg['role'],
                'content': msg['content']
            })
        
        return context
    
    def delete_conversation(self, conv_id: str) -> bool:
        """
        Delete a conversation.
        
        Args:
            conv_id (str): Conversation ID.
        
        Returns:
            bool: True if successful, False otherwise.
        """
        filepath = os.path.join(self.storage_dir, f"{conv_id}.json")
        
        if os.path.exists(filepath):
            os.remove(filepath)
            return True
        
        return False
    
    def _save_conversation(self, conv_id: str, conversation: Dict):
        """Save conversation to file."""
        filepath = os.path.join(self.storage_dir, f"{conv_id}.json")
        
        with open(filepath, 'w', encoding='utf-8') as f:
            json.dump(conversation, f, indent=2, ensure_ascii=False)
    
    def _generate_title(self, content: str, metadata: Optional[Dict] = None) -> str:
        """Generate conversation title from first message."""
        # Use container ID if available
        if metadata and 'container_id' in metadata:
            container_id = metadata['container_id']
            # Truncate content to first 30 chars
            snippet = content[:30].strip()
            if len(content) > 30:
                snippet += "..."
            return f"Container {container_id} - {snippet}"
        
        # Otherwise use content snippet
        snippet = content[:50].strip()
        if len(content) > 50:
            snippet += "..."
        return snippet
