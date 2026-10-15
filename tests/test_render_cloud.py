"""
Test Suite for REN-AI Render Cloud Compatibility & Security
Tests:
- Application imports and startup without desktop hardware
- Unauthenticated public /health and /api/health endpoints
- Cloud vs desktop settings and custom REN_DATA_DIR persistence
- Cloud authentication enforcement (auth cannot be silently disabled)
- Model provider factory (Ollama, Gemini, OpenAI, Mock)
- Clear actionable errors when cloud API keys are missing (no mock fallback)
- Hosted cloud provider inference (Gemini REST & OpenAI ChatCompletions)
- Cloud mode tool sandboxing (terminal & python execution blocked)
- Accurate platform capability reporting
"""

import os
import sys
from pathlib import Path
import unittest
from unittest.mock import patch, MagicMock

# Ensure workspace root is in sys.path
root_dir = Path(__file__).resolve().parent.parent
if str(root_dir) not in sys.path:
    sys.path.insert(0, str(root_dir))

from fastapi.testclient import TestClient

from ren.config.settings import settings

from api.server import app
from api.auth import verify_token, is_auth_mandatory, is_auth_enabled, set_configured_access_key
from ren.models import get_model_provider, set_model_provider, ModelProvider
from ren.models.cloud_provider import CloudModelProvider
from ren.models.ollama_provider import OllamaProvider
from ren.models.mock_provider import MockProvider
from ren.tools.registry import tool_registry
from ren.sessions.manager import session_manager


class TestRenderCloudCompatibility(unittest.TestCase):
    """Verifies all Render deployment, security, model, and tool isolation requirements."""

    def setUp(self):
        self.client = TestClient(app)
        self.orig_is_cloud = settings.IS_CLOUD
        self.orig_auth_token = os.environ.get("REN_AUTH_TOKEN")
        self.orig_access_key = os.environ.get("REN_ACCESS_KEY")
        self.orig_provider = settings.MODEL.PROVIDER
        self.orig_gemini_key = os.environ.get("GEMINI_API_KEY")
        self.orig_openai_key = os.environ.get("OPENAI_API_KEY")

    def tearDown(self):
        settings.IS_CLOUD = self.orig_is_cloud
        if self.orig_auth_token is not None:
            os.environ["REN_AUTH_TOKEN"] = self.orig_auth_token
        else:
            os.environ.pop("REN_AUTH_TOKEN", None)

        if self.orig_access_key is not None:
            os.environ["REN_ACCESS_KEY"] = self.orig_access_key
        else:
            os.environ.pop("REN_ACCESS_KEY", None)

        settings.MODEL.PROVIDER = self.orig_provider
        set_model_provider(None)

        if self.orig_gemini_key is not None:
            os.environ["GEMINI_API_KEY"] = self.orig_gemini_key
        else:
            os.environ.pop("GEMINI_API_KEY", None)

        if self.orig_openai_key is not None:
            os.environ["OPENAI_API_KEY"] = self.orig_openai_key
        else:
            os.environ.pop("OPENAI_API_KEY", None)

    # 1. Application Imports & Entry Point
    def test_app_and_server_entry_point(self):
        """Verifies api.server:app is an accessible FastAPI instance."""
        self.assertIsNotNone(app)
        self.assertEqual(app.title, "REN-AI Assistant API")

    # 2. Public Health Check Endpoints
    def test_public_health_check_unauthenticated(self):
        """Render health check must succeed unauthenticated on /health and /api/health without leaking secrets."""
        for path in ["/health", "/api/health"]:
            res = self.client.get(path)
            self.assertEqual(res.status_code, 200, f"Failed on {path}")
            data = res.json()
            self.assertIn("status", data)
            self.assertIn("version", data)
            self.assertIn("environment", data)
            self.assertIn("model_online", data)

            # Ensure no secret leakage
            body_str = res.text
            self.assertNotIn("api_key", body_str.lower())
            self.assertNotIn("ren_dev_admin", body_str)
            self.assertNotIn("secret_key", body_str.lower())

    # 3. Cloud Configuration & Persistence Directory
    def test_cloud_environment_detection_and_data_dir(self):
        """Verifies cloud mode detection and configurable REN_DATA_DIR persistence."""
        with patch.dict(os.environ, {"RENDER": "true", "REN_DATA_DIR": str(settings.PATHS.ROOT_DIR / "data")}):
            from ren.config.settings import SystemSettings, PathSettings
            test_paths = PathSettings()
            self.assertEqual(test_paths.DATA_DIR, (settings.PATHS.ROOT_DIR / "data").resolve())
            test_sys = SystemSettings()
            self.assertTrue(test_sys.IS_CLOUD)

    # 4. Production Authentication Security
    def test_cloud_auth_cannot_silently_disable(self):
        """In cloud mode, missing access key must deny protected access, not silently allow."""
        settings.IS_CLOUD = True
        os.environ.pop("REN_AUTH_TOKEN", None)
        os.environ.pop("REN_ACCESS_KEY", None)

        self.assertTrue(is_auth_mandatory())
        self.assertTrue(is_auth_enabled())
        # Verification without configured key in cloud mode must be denied
        self.assertFalse(verify_token("some_token", ip="127.0.0.1"))
        self.assertFalse(verify_token("", ip="127.0.0.1"))

    def test_protected_routes_require_valid_token_when_auth_configured(self):
        """Protected routes must reject unauthorized requests and accept valid tokens."""
        os.environ["REN_AUTH_TOKEN"] = "test_passkey_12345"

        # Without token -> 401
        res = self.client.get("/api/status")
        self.assertEqual(res.status_code, 401)

        # With wrong token -> 401
        res = self.client.get("/api/status", headers={"Authorization": "Bearer wrong_passkey"})
        self.assertEqual(res.status_code, 401)

        # With correct token -> 200
        res = self.client.get("/api/status", headers={"Authorization": "Bearer test_passkey_12345"})
        self.assertEqual(res.status_code, 200)

        # Auth verify endpoint
        verify_res = self.client.post("/api/auth/verify", json={"key": "test_passkey_12345"})
        self.assertEqual(verify_res.status_code, 200)
        self.assertTrue(verify_res.json()["valid"])

    # 5. Model Provider Selection & Cloud Adapter
    def test_model_provider_factory_routing(self):
        """Provider factory must return the correct class based on configuration."""
        # Ollama
        set_model_provider(None)
        p_ollama = get_model_provider(force_provider="ollama")
        self.assertIsInstance(p_ollama, OllamaProvider)

        # Mock
        set_model_provider(None)
        p_mock = get_model_provider(force_provider="mock")
        self.assertIsInstance(p_mock, MockProvider)

        # Gemini
        set_model_provider(None)
        p_gemini = get_model_provider(force_provider="gemini")
        self.assertIsInstance(p_gemini, CloudModelProvider)
        self.assertEqual(p_gemini.backend, "gemini")

        # OpenAI
        set_model_provider(None)
        p_openai = get_model_provider(force_provider="openai")
        self.assertIsInstance(p_openai, CloudModelProvider)
        self.assertEqual(p_openai.backend, "openai")

    # 6. Missing API Key Returns Actionable Error (No Silent Mock Fallback)
    def test_cloud_model_missing_api_key_fails_cleanly(self):
        """When API key is missing, cloud provider must return clear error and never fall back to mock."""
        provider = CloudModelProvider(provider_type="gemini", api_key="")
        self.assertFalse(provider.is_available())

        health = provider.health_check()
        self.assertFalse(health["online"])
        self.assertIn("GEMINI_API_KEY", health["error"])

        resp = provider.generate("Hello REN")
        self.assertIn("Error", resp)
        self.assertIn("GEMINI_API_KEY", resp)
        self.assertNotIn("Mock response", resp)

    # 7. Hosted Cloud Provider Inference Simulation
    @patch("requests.post")
    def test_gemini_cloud_generation(self, mock_post):
        """Verifies Gemini REST API payload formatting and response extraction."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "candidates": [{
                "content": {
                    "parts": [{"text": "Hello! I am REN running on Render Cloud."}]
                }
            }]
        }
        mock_post.return_value = mock_response

        provider = CloudModelProvider(provider_type="gemini", api_key="fake_gemini_key", model_name="gemini-1.5-flash")
        self.assertTrue(provider.is_available())

        result = provider.generate("Introduce yourself")
        self.assertEqual(result, "Hello! I am REN running on Render Cloud.")
        mock_post.assert_called_once()
        call_url = mock_post.call_args[0][0]
        self.assertIn("gemini-1.5-flash:generateContent", call_url)
        self.assertIn("fake_gemini_key", call_url)

    @patch("requests.post")
    def test_gemini_multimodal_image_payload(self, mock_post):
        """Verifies base64 images are properly formatted into inline_data for Gemini."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "candidates": [{
                "content": {
                    "parts": [{"text": "I see a blue test square."}]
                }
            }]
        }
        mock_post.return_value = mock_response

        provider = CloudModelProvider(provider_type="gemini", api_key="fake_key")
        test_img = "data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkWPjfDwAExwG5F82RlgAAAABJRU5ErkJggg=="
        res = provider.generate("Describe this", images=[test_img])
        self.assertEqual(res, "I see a blue test square.")

        sent_payload = mock_post.call_args[1]["json"]
        parts = sent_payload["contents"][0]["parts"]
        self.assertEqual(len(parts), 2)
        self.assertEqual(parts[0]["text"], "Describe this")
        self.assertEqual(parts[1]["inline_data"]["mime_type"], "image/png")

    @patch("requests.post")
    def test_openai_cloud_generation(self, mock_post):
        """Verifies OpenAI-compatible Chat Completions API integration."""
        mock_response = MagicMock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            "choices": [{
                "message": {"content": "Hello from Groq/OpenAI cloud endpoint."}
            }],
            "usage": {"completion_tokens": 8}
        }
        mock_post.return_value = mock_response

        provider = CloudModelProvider(
            provider_type="openai",
            api_key="fake_openai_key",
            base_url="https://api.openai.com/v1",
            model_name="gpt-4o-mini"
        )
        res = provider.generate("Ping")
        self.assertEqual(res, "Hello from Groq/OpenAI cloud endpoint.")
        sent_headers = mock_post.call_args[1]["headers"]
        self.assertEqual(sent_headers["Authorization"], "Bearer fake_openai_key")

    # 8. Unsafe Tool Disablement in Cloud Mode
    def test_cloud_mode_blocks_unsafe_local_tools(self):
        """In cloud mode, terminal and python execution must be blocked for unauthenticated users."""
        settings.IS_CLOUD = True

        # Terminal execution must be blocked
        term_res = tool_registry.execute_tool("terminal", {"command": "whoami"})
        self.assertFalse(term_res.success)
        self.assertIn("disabled in cloud", term_res.error.lower())

        # Arbitrary Python execution must be blocked
        py_res = tool_registry.execute_tool("python_execute", {"code": "import os; print(os.getcwd())"})
        self.assertFalse(py_res.success)
        self.assertIn("disabled in cloud", py_res.error.lower())

        # Safe read tools should still work without cloud gate block
        read_res = tool_registry.execute_tool("read_file", {"path": "README.md"})
        # Should not be blocked by cloud policy gate
        self.assertNotIn("disabled in cloud", (read_res.error or "").lower())


    # 9. Accurate Capability Reporting in Status
    def test_capabilities_accurately_reported(self):
        """System status endpoint must accurately reflect cloud environment and hardware capabilities."""
        settings.IS_CLOUD = True
        os.environ["REN_AUTH_TOKEN"] = "cap_test_passkey"

        res = self.client.get("/api/status", headers={"Authorization": "Bearer cap_test_passkey"})
        self.assertEqual(res.status_code, 200)
        data = res.json()
        caps = data.get("capabilities", {})

        self.assertTrue(caps.get("cloud_mode"))
        self.assertFalse(caps.get("desktop_hardware"))
        self.assertTrue(caps.get("speech_recognition_browser"))
        self.assertTrue(caps.get("tts_cloud"))
        self.assertTrue(caps.get("tts_browser"))
        self.assertFalse(caps.get("terminal_tools"))
        self.assertFalse(caps.get("python_execution"))


if __name__ == "__main__":
    unittest.main()
