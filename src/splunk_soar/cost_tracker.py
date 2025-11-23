"""
Cost tracking for AI API usage.
Calculates costs based on token usage and provider pricing.
"""

from typing import Dict, Tuple
import tiktoken

# Pricing per 1 million tokens (as of 2024)
PRICING = {
    'grok': {
        'grok-2-1212': {'input': 2.00, 'output': 10.00},
        'grok-beta': {'input': 5.00, 'output': 15.00},
    },
    'gemini': {
        'gemini-pro': {'input': 0.50, 'output': 1.50},
        'gemini-1.5-pro': {'input': 1.25, 'output': 5.00},
    },
    'openai': {
        'gpt-4': {'input': 30.00, 'output': 60.00},
        'gpt-4-turbo': {'input': 10.00, 'output': 30.00},
        'gpt-3.5-turbo': {'input': 0.50, 'output': 1.50},
    },
    'anthropic': {
        'claude-3-opus-20240229': {'input': 15.00, 'output': 75.00},
        'claude-3-sonnet-20240229': {'input': 3.00, 'output': 15.00},
        'claude-3-haiku-20240307': {'input': 0.25, 'output': 1.25},
    }
}

class CostTracker:
    """Track AI API costs based on token usage."""
    
    def __init__(self):
        """Initialize cost tracker."""
        self.encoding = None
        try:
            self.encoding = tiktoken.get_encoding("cl100k_base")
        except:
            pass  # tiktoken not available, will estimate
    
    def count_tokens(self, text: str) -> int:
        """
        Count tokens in text.
        
        Args:
            text (str): Text to count tokens for.
        
        Returns:
            int: Number of tokens.
        """
        if self.encoding:
            return len(self.encoding.encode(text))
        else:
            # Rough estimate: ~4 characters per token
            return len(text) // 4
    
    def calculate_cost(
        self, 
        provider: str, 
        model: str, 
        input_tokens: int, 
        output_tokens: int
    ) -> Dict[str, float]:
        """
        Calculate cost for API usage.
        
        Args:
            provider (str): AI provider (grok, gemini, openai, anthropic).
            model (str): Model name.
            input_tokens (int): Number of input tokens.
            output_tokens (int): Number of output tokens.
        
        Returns:
            Dict[str, float]: Cost breakdown with input_cost, output_cost, total_cost.
        """
        # Get pricing for provider/model
        pricing = PRICING.get(provider, {}).get(model)
        
        if not pricing:
            # Unknown model, return zero cost
            return {
                'input_cost': 0.0,
                'output_cost': 0.0,
                'total_cost': 0.0,
                'input_tokens': input_tokens,
                'output_tokens': output_tokens,
                'total_tokens': input_tokens + output_tokens,
                'pricing_available': False
            }
        
        # Calculate costs (pricing is per 1M tokens)
        input_cost = (input_tokens / 1_000_000) * pricing['input']
        output_cost = (output_tokens / 1_000_000) * pricing['output']
        total_cost = input_cost + output_cost
        
        return {
            'input_cost': round(input_cost, 6),
            'output_cost': round(output_cost, 6),
            'total_cost': round(total_cost, 6),
            'input_tokens': input_tokens,
            'output_tokens': output_tokens,
            'total_tokens': input_tokens + output_tokens,
            'pricing_available': True,
            'currency': 'USD'
        }
    
    def estimate_tokens(self, text: str) -> int:
        """
        Estimate tokens for text (alias for count_tokens).
        
        Args:
            text (str): Text to estimate.
        
        Returns:
            int: Estimated token count.
        """
        return self.count_tokens(text)
    
    def get_context_window(self, provider: str, model: str) -> int:
        """
        Get context window size for model.
        
        Args:
            provider (str): AI provider.
            model (str): Model name.
        
        Returns:
            int: Context window size in tokens.
        """
        context_windows = {
            'grok': {
                'grok-2-1212': 131_072,  # 128K tokens
                'grok-beta': 131_072,
            },
            'gemini': {
                'gemini-pro': 32_768,  # 32K
                'gemini-1.5-pro': 2_000_000,  # 2M
            },
            'openai': {
                'gpt-4': 8_192,
                'gpt-4-turbo': 128_000,
                'gpt-3.5-turbo': 16_385,
            },
            'anthropic': {
                'claude-3-opus-20240229': 200_000,
                'claude-3-sonnet-20240229': 200_000,
                'claude-3-haiku-20240307': 200_000,
            }
        }
        
        return context_windows.get(provider, {}).get(model, 8_192)
    
    def format_cost(self, cost: float) -> str:
        """
        Format cost for display.
        
        Args:
            cost (float): Cost in USD.
        
        Returns:
            str: Formatted cost string.
        """
        if cost < 0.01:
            return f"${cost:.6f}"
        elif cost < 1.00:
            return f"${cost:.4f}"
        else:
            return f"${cost:.2f}"
