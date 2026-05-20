<<<<<<< HEAD
"""LLM Providers."""

import os
from abc import ABC, abstractmethod


class LLMProvider(ABC):
    @abstractmethod
    def complete(self, prompt, **kwargs): pass
    @abstractmethod
    def chat(self, messages, **kwargs): pass


class OpenRouterProvider(LLMProvider):
    MODELS = {"haiku": "anthropic/claude-3-haiku", "sonnet": "anthropic/claude-3.5-sonnet", "gpt4": "openai/gpt-4-turbo"}
    
    def __init__(self, model="haiku", api_key=None):
        self.model = self.MODELS.get(model, model)
        self.api_key = api_key or os.environ.get("OPENROUTER_API_KEY", "")
        self.base_url = "https://openrouter.ai/api/v1"
        if not self.api_key:
            print("[Warning] OPENROUTER_API_KEY not set")
    
    def complete(self, prompt, max_tokens=500, **kwargs):
        try:
            import requests
            headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
            data = {"model": self.model, "prompt": prompt, "max_tokens": max_tokens}
            r = requests.post(f"{self.base_url}/complete", json=data, headers=headers, timeout=60)
            if r.status_code == 200:
                return r.json().get("choices", [{}])[0].get("text", "")
            return f"[Error {r.status_code}]"
        except Exception as e:
            return f"[Error] {e}"
    
    def chat(self, messages, **kwargs):
        try:
            import requests
            headers = {"Authorization": f"Bearer {self.api_key}", "Content-Type": "application/json"}
            data = {"model": self.model, "messages": [{"role": m["role"], "content": m["content"]} for m in messages]}
            r = requests.post(f"{self.base_url}/chat/completions", json=data, headers=headers, timeout=60)
            if r.status_code == 200:
                return r.json().get("choices", [{}])[0].get("message", {}).get("content", "")
            return f"[Error {r.status_code}]"
=======
"""LLM Providers - Multi-provider support."""

import os
import json
from abc import ABC, abstractmethod
from typing import Any


class LLMProvider(ABC):
    """Base LLM provider interface."""
    
    @abstractmethod
    def complete(self, prompt: str, **kwargs) -> str:
        """Complete text from prompt."""
        pass
    
    @abstractmethod
    def chat(self, messages: list[dict], **kwargs) -> str:
        """Chat completion from messages."""
        pass


class OpenRouterProvider(LLMProvider):
    """OpenRouter.ai with multiple models."""
    
    MODELS = {
        "haiku": "anthropic/claude-3-haiku",
        "sonnet": "anthropic/claude-3.5-sonnet",
        "opus": "anthropic/claude-3-opus",
        "gpt4": "openai/gpt-4-turbo",
        "gpt35": "openai/gpt-3.5-turbo",
        "mistral": "mistralai/mistral-7b-instruct",
    }
    
    def __init__(self, model: str = "haiku", api_key: str = None):
        self.model = self.MODELS.get(model, model)
        self.api_key = api_key or os.environ.get("OPENROUTER_API_KEY", "")
        self.base_url = "https://openrouter.ai/api/v1"
        self._validate()
    
    def _validate(self):
        if not self.api_key:
            print("[Warning] OPENROUTER_API_KEY not set")
    
    def complete(self, prompt: str, max_tokens: int = 500, **kwargs) -> str:
        """Complete text."""
        try:
            import requests
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://agent-autonomous",
                "X-Title": "Agent_Autonomous"
            }
            
            data = {
                "model": self.model,
                "prompt": prompt,
                "max_tokens": max_tokens,
                "temperature": kwargs.get("temperature", 0.7),
                "stop": kwargs.get("stop", ["```", "Output:"])
            }
            
            response = requests.post(
                f"{self.base_url}/complete",
                json=data,
                headers=headers,
                timeout=kwargs.get("timeout", 60)
            )
            
            if response.status_code == 200:
                return response.json().get("choices", [{}])[0].get("text", "")
            
            return f"[Error {response.status_code}] {response.text[:200]}"
        
        except ImportError:
            return "[Error] requests library not installed"
        except Exception as e:
            return f"[Error] {e}"
    
    def chat(self, messages: list[dict], **kwargs) -> str:
        """Chat completion."""
        try:
            import requests
            
            headers = {
                "Authorization": f"Bearer {self.api_key}",
                "Content-Type": "application/json",
                "HTTP-Referer": "https://agent-autonomous",
                "X-Title": "Agent_Autonomous"
            }
            
            # Convert to OpenAI format
            chat_msgs = [{"role": m["role"], "content": m["content"]} for m in messages]
            
            data = {
                "model": self.model,
                "messages": chat_msgs,
                "max_tokens": kwargs.get("max_tokens", 500),
                "temperature": kwargs.get("temperature", 0.7)
            }
            
            response = requests.post(
                f"{self.base_url}/chat/completions",
                json=data,
                headers=headers,
                timeout=kwargs.get("timeout", 60)
            )
            
            if response.status_code == 200:
                return response.json().get("choices", [{}])[0].get("message", {}).get("content", "")
            
            return f"[Error {response.status_code}] {response.text[:200]}"
        
        except Exception as e:
            return f"[Error] {e}"


class AnthropicProvider(LLMProvider):
    """Anthropic Claude API."""
    
    MODELS = {
        "claude-haiku": "claude-3-haiku-20240307",
        "claude-sonnet": "claude-3.5-sonnet-20240620",
        "claude-opus": "claude-3-opus-20240229",
    }
    
    def __init__(self, model: str = "claude-haiku", api_key: str = None):
        self.model = self.MODELS.get(model, model)
        self.api_key = api_key or os.environ.get("ANTHROPIC_API_KEY", "")
        self._validate()
    
    def _validate(self):
        if not self.api_key:
            print("[Warning] ANTHROPIC_API_KEY not set")
    
    def complete(self, prompt: str, **kwargs) -> str:
        return self.chat([{"role": "user", "content": prompt}], **kwargs)
    
    def chat(self, messages: list[dict], **kwargs) -> str:
        """Chat completion."""
        try:
            import requests
            
            headers = {
                "x-api-key": self.api_key,
                "Content-Type": "application/json",
                "anthropic-version": "2023-06-01"
            }
            
            data = {
                "model": self.model,
                "messages": messages,
                "max_tokens": kwargs.get("max_tokens", 500),
                "temperature": kwargs.get("temperature", 0.7)
            }
            
            response = requests.post(
                "https://api.anthropic.com/v1/messages",
                json=data,
                headers=headers,
                timeout=kwargs.get("timeout", 60)
            )
            
            if response.status_code == 200:
                content = response.json().get("content", [])
                if content:
                    return content[0].get("text", "")
            
            return f"[Error {response.status_code}] {response.text[:200]}"
        
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
        except Exception as e:
            return f"[Error] {e}"


class OllamaProvider(LLMProvider):
<<<<<<< HEAD
    def __init__(self, model="llama2", base_url="http://localhost:11434"):
        self.model = model
        self.base_url = base_url
    
    def complete(self, prompt, **kwargs):
        return self.chat([{"role": "user", "content": prompt}])
    
    def chat(self, messages, **kwargs):
        try:
            import requests
            r = requests.post(f"{self.base_url}/api/chat", json={"model": self.model, "messages": messages, "stream": False}, timeout=120)
            if r.status_code == 200:
                return r.json().get("message", {}).get("content", "")
            return f"[Error {r.status_code}]"
        except Exception as e:
            return "[Error] Ollama not running"


class MockProvider(LLMProvider):
    def complete(self, prompt, **kwargs): 
        return f"[Mock] {prompt[:50]}..."
    
    def chat(self, messages, **kwargs): 
=======
    """Ollama local models."""
    
    def __init__(self, model: str = "llama2", base_url: str = "http://localhost:11434"):
        self.model = model
        self.base_url = base_url
    
    def complete(self, prompt: str, **kwargs) -> str:
        return self.chat([{"role": "user", "content": prompt}], **kwargs)
    
    def chat(self, messages: list[dict], **kwargs) -> str:
        """Chat completion."""
        try:
            import requests
            
            data = {
                "model": self.model,
                "messages": messages,
                "stream": False
            }
            
            response = requests.post(
                f"{self.base_url}/api/chat",
                json=data,
                timeout=kwargs.get("timeout", 120)
            )
            
            if response.status_code == 200:
                return response.json().get("message", {}).get("content", "")
            
            return f"[Error {response.status_code}]"
        
        except Exception as e:
            return f"[Error] {e}"


class MockProvider(LLMProvider):
    """Mock provider for testing."""
    
    def complete(self, prompt: str, **kwargs) -> str:
        return f"[Mock] {prompt[:50]}..."
    
    def chat(self, messages: list[dict], **kwargs) -> str:
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
        last = messages[-1]["content"] if messages else ""
        return f"[Mock] {last[:50]}..."


<<<<<<< HEAD
PROVIDERS = {"openrouter": OpenRouterProvider, "ollama": OllamaProvider, "mock": MockProvider}


def get_provider(name=None, **kwargs):
    name = name or os.environ.get("LLM_PROVIDER", "openrouter")
    return PROVIDERS.get(name, OpenRouterProvider)(**kwargs)


def list_providers(): return list(PROVIDERS.keys())
=======
# Provider factory
PROVIDERS = {
    "openrouter": OpenRouterProvider,
    "anthropic": AnthropicProvider,
    "ollama": OllamaProvider,
    "mock": MockProvider,
}


def get_provider(name: str = None, **kwargs) -> LLMProvider:
    """Get provider by name."""
    name = name or os.environ.get("LLM_PROVIDER", "openrouter")
    
    provider_class = PROVIDERS.get(name, OpenRouterProvider)
    return provider_class(**kwargs)


def list_providers() -> list[str]:
    """List available providers."""
    return list(PROVIDERS.keys())


def list_models(provider: str = None) -> list[str]:
    """List models for provider."""
    if provider == "openrouter":
        return list(OpenRouterProvider.MODELS.keys())
    elif provider == "anthropic":
        return list(AnthropicProvider.MODELS.keys())
    elif provider == "ollama":
        return ["llama2", "codellama", "mistral", "mixtral"]
    return []
>>>>>>> 6cc640113baaec81d50bcd24ac5a288e867c6b95
