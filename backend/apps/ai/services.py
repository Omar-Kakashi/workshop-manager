"""AI Service Layer - LLM Integration."""
import os
import time
import requests
from typing import Dict, Any, List, Optional
from django.conf import settings
from openai import OpenAI
from anthropic import Anthropic


class AIService:
    """Main AI service for querying LLMs."""
    
    def __init__(self):
        """Initialize AI service with configured provider."""
        self.provider = getattr(settings, 'AI_PROVIDER', 'ollama')
        
        if self.provider == 'openai':
            api_key = getattr(settings, 'OPENAI_API_KEY', os.getenv('OPENAI_API_KEY'))
            self.client = OpenAI(api_key=api_key)
            self.model = getattr(settings, 'OPENAI_MODEL', 'gpt-4o-mini')
        elif self.provider == 'anthropic':
            api_key = getattr(settings, 'ANTHROPIC_API_KEY', os.getenv('ANTHROPIC_API_KEY'))
            self.client = Anthropic(api_key=api_key)
            self.model = getattr(settings, 'ANTHROPIC_MODEL', 'claude-3-5-sonnet-20241022')
        elif self.provider == 'ollama':
            self.ollama_url = getattr(settings, 'OLLAMA_URL', os.getenv('OLLAMA_URL', 'http://localhost:11434'))
            self.model = getattr(settings, 'OLLAMA_MODEL', 'llama3.2')
            self.client = None  # Ollama uses REST API directly
    
    def query(
        self,
        prompt: str,
        context: Dict[str, Any],
        system_message: Optional[str] = None
    ) -> Dict[str, Any]:
        """
        Query the AI with a prompt and context.
        
        Args:
            prompt: User's question or request
            context: Workshop data context (jobs, techs, performance, etc.)
            system_message: System instructions for the AI
        
        Returns:
            Dictionary with response_text, processing_time_ms, and response_data
        """
        start_time = time.time()
        
        if system_message is None:
            system_message = self._get_default_system_message()
        
        # Build context string
        context_str = self._format_context(context)
        full_prompt = f"{context_str}\n\nUser Question: {prompt}"
        
        try:
            if self.provider == 'openai':
                response = self._query_openai(full_prompt, system_message)
            elif self.provider == 'anthropic':
                response = self._query_anthropic(full_prompt, system_message)
            elif self.provider == 'ollama':
                response = self._query_ollama(full_prompt, system_message)
            else:
                raise ValueError(f"Unsupported AI provider: {self.provider}")
            
            processing_time = int((time.time() - start_time) * 1000)
            
            return {
                'response_text': response,
                'processing_time_ms': processing_time,
                'response_data': context  # Include context for reference
            }
        except Exception as e:
            return {
                'response_text': f"I encountered an error processing your request: {str(e)}",
                'processing_time_ms': int((time.time() - start_time) * 1000),
                'response_data': {'error': str(e)}
            }
    
    def _query_openai(self, prompt: str, system_message: str) -> str:
        """Query OpenAI API."""
        response = self.client.chat.completions.create(
            model=self.model,
            messages=[
                {"role": "system", "content": system_message},
                {"role": "user", "content": prompt}
            ],
            temperature=0.7,
            max_tokens=1500
        )
        return response.choices[0].message.content
    
    def _query_anthropic(self, prompt: str, system_message: str) -> str:
        """Query Anthropic API."""
        response = self.client.messages.create(
            model=self.model,
            max_tokens=1500,
            system=system_message,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        return response.content[0].text
    
    def _query_ollama(self, prompt: str, system_message: str) -> str:
        """Query Ollama local LLM (FREE)."""
        try:
            response = requests.post(
                f"{self.ollama_url}/api/generate",
                json={
                    "model": self.model,
                    "prompt": f"{system_message}\n\n{prompt}",
                    "stream": False,
                    "options": {
                        "temperature": 0.7,
                        "num_predict": 1500
                    }
                },
                timeout=60
            )
            response.raise_for_status()
            return response.json().get('response', '')
        except requests.exceptions.ConnectionError:
            return "⚠️ Ollama is not running. Please start Ollama with: `ollama serve` or install it from https://ollama.ai"
        except Exception as e:
            return f"Error connecting to Ollama: {str(e)}. Make sure Ollama is running with: `ollama serve`"
    
    def _get_default_system_message(self) -> str:
        """Get default system message for workshop AI assistant."""
        return """You are an AI assistant for an automotive workshop management system.

Your role is to help workshop managers, owners, and service managers analyze their operations and make data-driven decisions.

Key capabilities:
1. Analyze capacity and resource utilization
2. Track technician productivity and production objectives
3. Monitor promise times and deadlines
4. Identify revenue opportunities
5. Detect quality issues and training needs
6. Predict future capacity needs
7. Track customer retention

Guidelines:
- Be concise and actionable
- Use specific numbers and metrics from the provided context
- Prioritize critical issues over minor ones
- Suggest concrete next steps
- Use automotive industry terminology
- Format responses with clear sections using emojis for visual hierarchy
- When analyzing problems, identify root causes
- Always tie insights to business impact (revenue, customer satisfaction, efficiency)

Response format:
- Use 📊 for data/analysis
- Use ⚠️ for warnings/alerts
- Use 💡 for recommendations
- Use 🎯 for specific actions
- Use 💰 for revenue/cost information
"""
    
    def _format_context(self, context: Dict[str, Any]) -> str:
        """Format workshop context into readable prompt."""
        sections = []
        
        if 'workshop_info' in context:
            sections.append(f"Workshop: {context['workshop_info']}")
        
        if 'current_jobs' in context:
            sections.append(f"Current Jobs:\n{self._format_list(context['current_jobs'])}")
        
        if 'technicians' in context:
            sections.append(f"Technicians:\n{self._format_list(context['technicians'])}")
        
        if 'performance_metrics' in context:
            sections.append(f"Performance Metrics:\n{self._format_dict(context['performance_metrics'])}")
        
        if 'capacity_info' in context:
            sections.append(f"Capacity Information:\n{self._format_dict(context['capacity_info'])}")
        
        return "\n\n".join(sections)
    
    def _format_list(self, items: List[Any]) -> str:
        """Format list items."""
        if not items:
            return "- None"
        return "\n".join([f"- {item}" for item in items])
    
    def _format_dict(self, data: Dict[str, Any]) -> str:
        """Format dictionary data."""
        if not data:
            return "- No data"
        return "\n".join([f"- {k}: {v}" for k, v in data.items()])


# Singleton instance
ai_service = AIService()
