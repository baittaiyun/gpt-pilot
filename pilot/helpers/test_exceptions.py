from unittest.mock import MagicMock
import json

from helpers.exceptions import (
    ApiKeyNotDefinedError,
    CommandFinishedEarly,
    TokenLimitError,
    TooDeepRecursionError,
    ApiError,
    GracefulExit,
)


class TestApiKeyNotDefinedError:
    def test_stores_env_key(self):
        err = ApiKeyNotDefinedError("OPENAI_API_KEY")
        assert err.env_key == "OPENAI_API_KEY"
        assert "OPENAI_API_KEY" in str(err)

    def test_is_exception(self):
        err = ApiKeyNotDefinedError("KEY")
        assert isinstance(err, Exception)


class TestCommandFinishedEarly:
    def test_default_message(self):
        err = CommandFinishedEarly()
        assert "Command finished before timeout" in err.message

    def test_custom_message(self):
        err = CommandFinishedEarly("Custom msg")
        assert err.message == "Custom msg"
        assert str(err) == "Custom msg"


class TestTokenLimitError:
    def test_stores_token_counts(self):
        err = TokenLimitError(5000, 4096)
        assert err.tokens_in_messages == 5000
        assert err.max_tokens == 4096
        assert "5000" in str(err)
        assert "4096" in str(err)

    def test_default_max_tokens(self):
        from const.llm import MAX_GPT_MODEL_TOKENS
        err = TokenLimitError(5000)
        assert err.max_tokens == MAX_GPT_MODEL_TOKENS


class TestTooDeepRecursionError:
    def test_default_message(self):
        err = TooDeepRecursionError()
        assert err.message == "Recursion is too deep!"

    def test_custom_message(self):
        err = TooDeepRecursionError("Too deep!")
        assert err.message == "Too deep!"


class TestApiError:
    def test_basic_error(self):
        err = ApiError("Something went wrong")
        assert err.message == "Something went wrong"
        assert err.response is None
        assert err.response_json is None

    def test_with_json_response(self):
        mock_response = MagicMock()
        mock_response.text = json.dumps({"error": "bad request"})
        err = ApiError("API failed", response=mock_response)
        assert err.response is mock_response
        assert err.response_json == {"error": "bad request"}

    def test_with_non_json_response(self):
        mock_response = MagicMock()
        mock_response.text = "not json"
        err = ApiError("API failed", response=mock_response)
        assert err.response_json is None

    def test_response_without_text(self):
        mock_response = MagicMock(spec=[])  # no 'text' attribute
        err = ApiError("API failed", response=mock_response)
        assert err.response_json is None


class TestGracefulExit:
    def test_default_message(self):
        err = GracefulExit()
        assert err.message == "Graceful exit"

    def test_custom_message(self):
        err = GracefulExit("Shutting down gracefully")
        assert err.message == "Shutting down gracefully"

    def test_is_exception(self):
        assert isinstance(GracefulExit(), Exception)
