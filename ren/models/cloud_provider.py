"""
Cloud Hosted Model Provider for REN-AI
Provides direct, low-latency cloud inference via hosted APIs:
- Google Gemini API (gemini-1.5-flash, gemini-2.0-flash, gemini-1.5-pro)
- OpenAI & Compatible APIs (OpenAI, OpenRouter, Groq, Together, DeepSeek)
Supports streaming token generation (SSE), multimodal base64 image inputs,
and cancellation checks without requiring heavy native SDKs.
"""

import time
import json
import re
import requests
from typing import Dict, Any, Optional, List, Callable, Tuple

from ren.models.provider import ModelProvider
from ren.config.settings import settings
from ren.monitoring.logger import agent_logger, error_logger
from ren.monitoring.performance import perf_monitor


class CloudModelProvider(ModelProvider):
    """Unified cloud adapter for hosted hosted model APIs (Gemini and OpenAI-compatible)."""

    def __init__(
        self,
        provider_type: Optional[str] = None,
        model_name: Optional[str] = None,
        api_key: Optional[str] = None,
        base_url: Optional[str] = None,
        timeout: Optional[int] = None,
    ):
        raw_type = (provider_type or settings.MODEL.PROVIDER).lower()
        if raw_type in ("gemini", "google"):
            self.backend = "gemini"
        elif raw_type in ("openai", "openrouter", "groq"):
            self.backend = "openai"
        else:
            # Auto-detect from available keys
            if settings.MODEL.GEMINI_API_KEY or api_key:
                self.backend = "gemini"
            elif settings.MODEL.OPENAI_API_KEY:
                self.backend = "openai"
            else:
                self.backend = "gemini"  # Default cloud backend

        self.timeout = timeout or settings.MODEL.TIMEOUT_SECONDS

        if self.backend == "gemini":
            self.api_key = (api_key or settings.MODEL.GEMINI_API_KEY or "").strip()
            self.model_name = model_name or settings.MODEL.MODEL_NAME or settings.MODEL.CLOUD_MODEL_NAME or "gemini-1.5-flash"
            self.base_url = "https://generativelanguage.googleapis.com/v1beta"
        else:
            self.api_key = (api_key or settings.MODEL.OPENAI_API_KEY or "").strip()
            self.model_name = model_name or settings.MODEL.MODEL_NAME or settings.MODEL.CLOUD_MODEL_NAME or "gpt-4o-mini"
            self.base_url = (base_url or settings.MODEL.OPENAI_BASE_URL).rstrip("/")

    @property
    def provider_type(self) -> str:
        return self.backend

    def supports_vision(self) -> bool:
        """Both Gemini and modern cloud models natively support vision."""
        if self.backend == "gemini":
            return True
        m_lower = self.model_name.lower()
        vision_indicators = ["vision", "gpt-4", "claude", "gemini", "llama-3.2", "qwen", "vl", "o1", "o3", "4o"]
        return any(ind in m_lower for ind in vision_indicators)

    def is_available(self) -> bool:
        """Checks if required API key is configured."""
        return bool(self.api_key)

    def health_check(self) -> Dict[str, Any]:
        """Verifies API key presence and provider connectivity without leaking secrets."""
        if not self.api_key:
            key_name = "GEMINI_API_KEY" if self.backend == "gemini" else "OPENAI_API_KEY"
            return {
                "online": False,
                "provider": self.backend,
                "active_model": self.model_name,
                "supports_vision": self.supports_vision(),
                "error": f"Missing API key. Set {key_name} in Render environment variables or .env file.",
            }

        start_t = time.perf_counter()
        try:
            if self.backend == "gemini":
                url = f"{self.base_url}/models/{self.model_name}?key={self.api_key}"
                r = requests.get(url, timeout=5)
                latency = time.perf_counter() - start_t
                if r.status_code == 200:
                    return {
                        "online": True,
                        "provider": "gemini",
                        "active_model": self.model_name,
                        "supports_vision": True,
                        "latency": round(latency, 3),
                    }
                else:
                    err_msg = r.json().get("error", {}).get("message", f"HTTP {r.status_code}")
                    return {
                        "online": False,
                        "provider": "gemini",
                        "active_model": self.model_name,
                        "supports_vision": True,
                        "error": f"Gemini API returned error: {err_msg}",
                    }
            else:
                url = f"{self.base_url}/models"
                headers = {"Authorization": f"Bearer {self.api_key}"}
                r = requests.get(url, headers=headers, timeout=5)
                latency = time.perf_counter() - start_t
                if r.status_code in (200, 404):  # Some compatible providers don't have /models but auth is valid
                    return {
                        "online": True,
                        "provider": self.backend,
                        "active_model": self.model_name,
                        "supports_vision": self.supports_vision(),
                        "latency": round(latency, 3),
                    }
                else:
                    return {
                        "online": False,
                        "provider": self.backend,
                        "active_model": self.model_name,
                        "supports_vision": self.supports_vision(),
                        "error": f"OpenAI API error: HTTP {r.status_code}",
                    }
        except Exception as e:
            return {
                "online": False,
                "provider": self.backend,
                "active_model": self.model_name,
                "supports_vision": self.supports_vision(),
                "error": str(e),
            }

    def _clean_base64_images(self, images: Optional[List[str]]) -> List[Tuple[str, str]]:
        """Extracts (mime_type, raw_base64) from image strings."""
        cleaned = []
        for img in (images or []):
            if not img:
                continue
            img_str = img.strip()
            mime = "image/jpeg"
            raw_b64 = img_str
            if img_str.startswith("data:") and "," in img_str:
                header, raw_b64 = img_str.split(",", 1)
                match = re.search(r"data:([^;]+);", header)
                if match:
                    mime = match.group(1)
            cleaned.append((mime, raw_b64.strip()))
        return cleaned

    def _execute_gemini_request(
        self,
        prompt: str,
        images: Optional[List[str]] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        token_callback: Optional[Callable[[str], None]] = None,
        cancel_check: Optional[Callable[[], bool]] = None,
    ) -> Tuple[bool, str, int, str]:
        """Calls Google Gemini REST API with streaming or non-streaming."""
        if not self.api_key:
            return False, "", 0, "GEMINI_API_KEY environment variable is not configured on Render."

        clean_imgs = self._clean_base64_images(images)
        parts: List[Dict[str, Any]] = [{"text": prompt}]
        for mime, b64 in clean_imgs:
            parts.append({
                "inline_data": {
                    "mime_type": mime,
                    "data": b64
                }
            })

        payload = {
            "contents": [{"parts": parts}],
            "generationConfig": {
                "temperature": temperature if temperature is not None else settings.MODEL.DEFAULT_TEMPERATURE,
                "maxOutputTokens": max_tokens or settings.MODEL.MAX_TOKENS_AGENT,
            }
        }

        # Streaming mode if token_callback is provided
        if token_callback or cancel_check:
            url = f"{self.base_url}/models/{self.model_name}:streamGenerateContent?alt=sse&key={self.api_key}"
            try:
                r = requests.post(url, json=payload, stream=True, timeout=self.timeout)
                if r.status_code != 200:
                    try:
                        err = r.json().get("error", {}).get("message", r.text)
                    except Exception:
                        err = r.text
                    return False, "", 0, f"Gemini API error ({r.status_code}): {err}"

                accumulated = []
                token_count = 0
                for line in r.iter_lines():
                    if cancel_check and cancel_check():
                        r.close()
                        return True, "".join(accumulated).strip(), token_count, "Cancelled"
                    if not line:
                        continue
                    line_str = line.decode("utf-8")
                    if line_str.startswith("data: "):
                        data_json = line_str[6:].strip()
                        if not data_json:
                            continue
                        try:
                            parsed = json.loads(data_json)
                            candidates = parsed.get("candidates", [])
                            if candidates:
                                parts_out = candidates[0].get("content", {}).get("parts", [])
                                for part in parts_out:
                                    t = part.get("text", "")
                                    if t:
                                        accumulated.append(t)
                                        token_count += 1
                                        if token_callback:
                                            token_callback(t)
                        except Exception:
                            continue

                full_text = "".join(accumulated).strip()
                return True, full_text, token_count, ""
            except Exception as e:
                return False, "", 0, str(e)
        else:
            url = f"{self.base_url}/models/{self.model_name}:generateContent?key={self.api_key}"
            try:
                r = requests.post(url, json=payload, timeout=self.timeout)
                if r.status_code != 200:
                    try:
                        err = r.json().get("error", {}).get("message", r.text)
                    except Exception:
                        err = r.text
                    return False, "", 0, f"Gemini API error ({r.status_code}): {err}"

                data = r.json()
                candidates = data.get("candidates", [])
                if candidates:
                    parts_out = candidates[0].get("content", {}).get("parts", [])
                    text = "".join(p.get("text", "") for p in parts_out).strip()
                    tokens = len(text.split())
                    return True, text, tokens, ""
                return False, "", 0, "No response candidates returned by Gemini."
            except Exception as e:
                return False, "", 0, str(e)

    def _execute_openai_request(
        self,
        messages: List[Dict[str, Any]],
        images: Optional[List[str]] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        token_callback: Optional[Callable[[str], None]] = None,
        cancel_check: Optional[Callable[[], bool]] = None,
    ) -> Tuple[bool, str, int, str]:
        """Calls OpenAI-compatible Chat Completions API with streaming or non-streaming."""
        if not self.api_key:
            return False, "", 0, "OPENAI_API_KEY environment variable is not configured on Render."

        clean_imgs = self._clean_base64_images(images)
        formatted_messages = list(messages)

        # Attach images to last user message if present
        if clean_imgs and formatted_messages:
            last_msg = dict(formatted_messages[-1])
            content_list: List[Dict[str, Any]] = [{"type": "text", "text": last_msg.get("content", "")}]
            for mime, b64 in clean_imgs:
                content_list.append({
                    "type": "image_url",
                    "image_url": {"url": f"data:{mime};base64,{b64}"}
                })
            last_msg["content"] = content_list
            formatted_messages[-1] = last_msg

        url = f"{self.base_url}/chat/completions"
        headers = {
            "Authorization": f"Bearer {self.api_key}",
            "Content-Type": "application/json",
        }
        payload: Dict[str, Any] = {
            "model": self.model_name,
            "messages": formatted_messages,
            "temperature": temperature if temperature is not None else settings.MODEL.DEFAULT_TEMPERATURE,
            "max_tokens": max_tokens or settings.MODEL.MAX_TOKENS_AGENT,
        }

        if token_callback or cancel_check:
            payload["stream"] = True
            try:
                r = requests.post(url, json=payload, headers=headers, stream=True, timeout=self.timeout)
                if r.status_code != 200:
                    return False, "", 0, f"OpenAI API error ({r.status_code}): {r.text}"

                accumulated = []
                token_count = 0
                for line in r.iter_lines():
                    if cancel_check and cancel_check():
                        r.close()
                        return True, "".join(accumulated).strip(), token_count, "Cancelled"
                    if not line:
                        continue
                    line_str = line.decode("utf-8")
                    if line_str.startswith("data: "):
                        data_part = line_str[6:].strip()
                        if data_part == "[DONE]":
                            break
                        try:
                            parsed = json.loads(data_part)
                            delta = parsed.get("choices", [{}])[0].get("delta", {})
                            content = delta.get("content", "")
                            if content:
                                accumulated.append(content)
                                token_count += 1
                                if token_callback:
                                    token_callback(content)
                        except Exception:
                            continue

                full_text = "".join(accumulated).strip()
                return True, full_text, token_count, ""
            except Exception as e:
                return False, "", 0, str(e)
        else:
            payload["stream"] = False
            try:
                r = requests.post(url, json=payload, headers=headers, timeout=self.timeout)
                if r.status_code != 200:
                    return False, "", 0, f"OpenAI API error ({r.status_code}): {r.text}"
                data = r.json()
                text = data.get("choices", [{}])[0].get("message", {}).get("content", "").strip()
                token_count = data.get("usage", {}).get("completion_tokens", len(text.split()))
                return True, text, token_count, ""
            except Exception as e:
                return False, "", 0, str(e)

    def generate(
        self,
        prompt: str,
        images: Optional[List[str]] = None,
        max_tokens: Optional[int] = None,
        temperature: Optional[float] = None,
        token_callback: Optional[Callable[[str], None]] = None,
        cancel_check: Optional[Callable[[], bool]] = None,
        **kwargs
    ) -> str:
        """Generates completion using the configured cloud backend."""
        if not self.api_key:
            key_name = "GEMINI_API_KEY" if self.backend == "gemini" else "OPENAI_API_KEY"
            err = (
                f"Error: Cloud model provider '{self.backend}' is configured, but no API key was found.\n"
                f"Please set {key_name} in your Render environment variables or .env file to enable cloud inference."
            )
            agent_logger.warning(err)
            return err

        start_t = time.perf_counter()
        if self.backend == "gemini":
            success, text, tokens, raw_err = self._execute_gemini_request(
                prompt=prompt,
                images=images,
                max_tokens=max_tokens,
                temperature=temperature,
                token_callback=token_callback,
                cancel_check=cancel_check,
            )
        else:
            messages = [{"role": "user", "content": prompt}]
            success, text, tokens, raw_err = self._execute_openai_request(
                messages=messages,
                images=images,
                max_tokens=max_tokens,
                temperature=temperature,
                token_callback=token_callback,
                cancel_check=cancel_check,
            )

        dur = time.perf_counter() - start_t
        if success:
            perf_monitor.record_llm_call(latency=dur, tokens_generated=tokens, model=self.model_name)
            return text

        error_logger.error(f"Cloud model inference error ({self.model_name}): {raw_err}")
        return f"Error: Cloud inference failed on {self.model_name}: {raw_err}"

    def chat(
        self,
        messages: List[Dict[str, Any]],
        images: Optional[List[str]] = None,
        **kwargs
    ) -> str:
        """Generates response for structured message history."""
        if not self.api_key:
            key_name = "GEMINI_API_KEY" if self.backend == "gemini" else "OPENAI_API_KEY"
            return (
                f"Error: Cloud model provider '{self.backend}' is configured, but no API key was found.\n"
                f"Please set {key_name} in your Render environment variables or .env file."
            )

        if self.backend == "openai":
            start_t = time.perf_counter()
            success, text, tokens, raw_err = self._execute_openai_request(
                messages=messages,
                images=images,
                max_tokens=kwargs.get("max_tokens"),
                temperature=kwargs.get("temperature"),
                token_callback=kwargs.get("token_callback"),
                cancel_check=kwargs.get("cancel_check"),
            )
            dur = time.perf_counter() - start_t
            if success:
                perf_monitor.record_llm_call(latency=dur, tokens_generated=tokens, model=self.model_name)
                return text
            return f"Error: Cloud inference failed on {self.model_name}: {raw_err}"
        else:
            # Flatten chat messages for Gemini
            conversation_parts = []
            for m in messages:
                role = "User" if m.get("role") == "user" else "Assistant"
                conversation_parts.append(f"{role}: {m.get('content', '')}")
            conversation_parts.append("Assistant:")
            flattened_prompt = "\n\n".join(conversation_parts)
            return self.generate(flattened_prompt, images=images, **kwargs)
