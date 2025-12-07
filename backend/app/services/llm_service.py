import os
from typing import Optional, Dict, Any
from enum import Enum

class LLMProvider(str, Enum):
    OPENAI = "openai"
    ANTHROPIC = "anthropic"
    OLLAMA = "ollama"
    GEMINI = "gemini"
    CUSTOM = "custom"

class LLMService:
    def __init__(self):
        self.provider = os.getenv("LLM_PROVIDER", "openai").lower()
        self.api_key = os.getenv("LLM_API_KEY", "")
        self.base_url = os.getenv("LLM_BASE_URL", "")
        self.model = os.getenv("LLM_MODEL", "gpt-4-turbo-preview")
        
        if not self.api_key and self.provider in ["openai", "anthropic", "gemini"]:
            raise ValueError(f"LLM_API_KEY environment variable is required for {self.provider} provider")
    
    async def generate(self, prompt: str, system_prompt: Optional[str] = None, max_tokens: int = 2000) -> str:
        """Generate a response from the LLM"""
        if self.provider == LLMProvider.OPENAI:
            return await self._generate_openai(prompt, system_prompt, max_tokens)
        elif self.provider == LLMProvider.ANTHROPIC:
            return await self._generate_anthropic(prompt, system_prompt, max_tokens)
        elif self.provider == LLMProvider.OLLAMA:
            return await self._generate_ollama(prompt, system_prompt, max_tokens)
        elif self.provider == LLMProvider.GEMINI:
            return await self._generate_gemini(prompt, system_prompt, max_tokens)
        elif self.provider == LLMProvider.CUSTOM:
            return await self._generate_custom(prompt, system_prompt, max_tokens)
        else:
            raise ValueError(f"Unsupported LLM provider: {self.provider}")
    
    async def _generate_openai(self, prompt: str, system_prompt: Optional[str] = None, max_tokens: int = 2000) -> str:
        """Generate using OpenAI API"""
        try:
            from openai import AsyncOpenAI
            
            client = AsyncOpenAI(api_key=self.api_key)
            
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            response = await client.chat.completions.create(
                model=self.model,
                messages=messages,
                max_tokens=max_tokens,
                temperature=0.7
            )
            
            return response.choices[0].message.content
        except ImportError:
            raise ImportError("openai package is required. Install it with: pip install openai")
        except Exception as e:
            raise Exception(f"OpenAI API error: {str(e)}")
    
    async def _generate_anthropic(self, prompt: str, system_prompt: Optional[str] = None, max_tokens: int = 2000) -> str:
        """Generate using Anthropic Claude API"""
        try:
            from anthropic import AsyncAnthropic
            
            client = AsyncAnthropic(api_key=self.api_key)
            
            message_content = prompt
            if system_prompt:
                message_content = f"{system_prompt}\n\n{prompt}"
            
            response = await client.messages.create(
                model=self.model,
                max_tokens=max_tokens,
                messages=[{"role": "user", "content": message_content}]
            )
            
            return response.content[0].text
        except ImportError:
            raise ImportError("anthropic package is required. Install it with: pip install anthropic")
        except Exception as e:
            raise Exception(f"Anthropic API error: {str(e)}")
    
    async def _generate_ollama(self, prompt: str, system_prompt: Optional[str] = None, max_tokens: int = 2000) -> str:
        """Generate using Ollama (local or self-hosted)"""
        try:
            import httpx
            
            base_url = self.base_url or "http://localhost:11434"
            url = f"{base_url}/api/generate"
            
            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    url,
                    json={
                        "model": self.model,
                        "prompt": full_prompt,
                        "stream": False
                    },
                    timeout=120.0
                )
                response.raise_for_status()
                data = response.json()
                return data.get("response", "")
        except ImportError:
            raise ImportError("httpx package is required. Install it with: pip install httpx")
        except Exception as e:
            raise Exception(f"Ollama API error: {str(e)}")
    
    async def _generate_gemini(self, prompt: str, system_prompt: Optional[str] = None, max_tokens: int = 2000) -> str:
        """Generate using Google Gemini API"""
        try:
            import google.generativeai as genai
            
            genai.configure(api_key=self.api_key)
            
            # Gemini uses a different model format
            model_name = self.model if self.model else "gemini-pro"
            
            # Combine system prompt and user prompt
            full_prompt = prompt
            if system_prompt:
                full_prompt = f"{system_prompt}\n\n{prompt}"
            
            model = genai.GenerativeModel(model_name)
            
            # Generate content
            response = await model.generate_content_async(
                full_prompt,
                generation_config={
                    "max_output_tokens": max_tokens,
                    "temperature": 0.7,
                }
            )
            
            return response.text
        except ImportError:
            raise ImportError("google-generativeai package is required. Install it with: pip install google-generativeai")
        except Exception as e:
            raise Exception(f"Gemini API error: {str(e)}")
    
    async def _generate_custom(self, prompt: str, system_prompt: Optional[str] = None, max_tokens: int = 2000) -> str:
        """Generate using a custom OpenAI-compatible API"""
        try:
            import httpx
            
            if not self.base_url:
                raise ValueError("LLM_BASE_URL is required for custom provider")
            
            url = f"{self.base_url}/v1/chat/completions"
            
            messages = []
            if system_prompt:
                messages.append({"role": "system", "content": system_prompt})
            messages.append({"role": "user", "content": prompt})
            
            headers = {
                "Content-Type": "application/json"
            }
            if self.api_key:
                headers["Authorization"] = f"Bearer {self.api_key}"
            
            async with httpx.AsyncClient() as client:
                response = await client.post(
                    url,
                    headers=headers,
                    json={
                        "model": self.model,
                        "messages": messages,
                        "max_tokens": max_tokens,
                        "temperature": 0.7
                    },
                    timeout=120.0
                )
                response.raise_for_status()
                data = response.json()
                return data["choices"][0]["message"]["content"]
        except ImportError:
            raise ImportError("httpx package is required. Install it with: pip install httpx")
        except Exception as e:
            raise Exception(f"Custom API error: {str(e)}")

# Singleton instance
_llm_service: Optional[LLMService] = None

def get_llm_service() -> LLMService:
    """Get or create LLM service instance"""
    global _llm_service
    if _llm_service is None:
        _llm_service = LLMService()
    return _llm_service

