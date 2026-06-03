import json
from unittest.mock import patch, MagicMock

from utils.describe import _get_describe_messages, describe_file, DESCRIBE_PROMPT


class TestGetDescribeMessages:
    def test_returns_system_and_user_messages(self):
        messages = _get_describe_messages("app.py", "print('hello')")
        assert len(messages) == 2
        assert messages[0]["role"] == "system"
        assert messages[0]["content"] == DESCRIBE_PROMPT
        assert messages[1]["role"] == "user"
        assert "app.py" in messages[1]["content"]
        assert "print('hello')" in messages[1]["content"]

    def test_file_path_in_user_message(self):
        messages = _get_describe_messages("src/utils/helper.js", "const x = 1;")
        assert "src/utils/helper.js" in messages[1]["content"]


class TestDescribeFile:
    @patch.dict('os.environ', {'FILTER_RELEVANT_FILES': 'false'})
    def test_returns_empty_when_filter_disabled(self):
        result = describe_file(MagicMock(), "test.py", "content")
        assert result == ''

    @patch.dict('os.environ', {'FILTER_RELEVANT_FILES': '0'})
    def test_returns_empty_when_filter_zero(self):
        result = describe_file(MagicMock(), "test.py", "content")
        assert result == ''

    @patch.dict('os.environ', {'FILTER_RELEVANT_FILES': 'no'})
    def test_returns_empty_when_filter_no(self):
        result = describe_file(MagicMock(), "test.py", "content")
        assert result == ''

    @patch.dict('os.environ', {'FILTER_RELEVANT_FILES': 'off'})
    def test_returns_empty_when_filter_off(self):
        result = describe_file(MagicMock(), "test.py", "content")
        assert result == ''

    @patch.dict('os.environ', {'FILTER_RELEVANT_FILES': 'true', 'MODEL_NAME': 'gpt-4-turbo'})
    def test_returns_empty_for_empty_content(self):
        result = describe_file(MagicMock(), "test.py", "")
        assert result == "(empty)"

    @patch.dict('os.environ', {'FILTER_RELEVANT_FILES': 'true', 'MODEL_NAME': 'gpt-4-turbo'})
    def test_returns_empty_for_whitespace_content(self):
        result = describe_file(MagicMock(), "test.py", "   ")
        assert result == "(empty)"

    @patch.dict('os.environ', {'FILTER_RELEVANT_FILES': 'true', 'MODEL_NAME': 'local-llm'})
    def test_returns_empty_for_unknown_model(self):
        result = describe_file(MagicMock(), "test.py", "content")
        assert result == ''

    @patch('utils.describe.create_gpt_chat_completion')
    @patch.dict('os.environ', {'FILTER_RELEVANT_FILES': 'true', 'MODEL_NAME': 'gpt-4-turbo'})
    def test_successful_description(self, mock_completion):
        mock_completion.return_value = {
            'text': json.dumps({
                'summary': 'This file handles user auth.',
                'references': ['utils/db.py', 'models/user.py']
            })
        }
        result = describe_file(MagicMock(), "auth.py", "def login(): pass")
        assert "user auth" in result
        assert "utils/db.py" in result

    @patch('utils.describe.create_gpt_chat_completion')
    @patch.dict('os.environ', {'FILTER_RELEVANT_FILES': 'true', 'MODEL_NAME': 'gpt-4-turbo'})
    def test_description_no_references(self, mock_completion):
        mock_completion.return_value = {
            'text': json.dumps({
                'summary': 'Entry point.',
                'references': []
            })
        }
        result = describe_file(MagicMock(), "main.py", "def main(): pass")
        assert "Entry point." in result
        assert "References" not in result

    @patch('utils.describe.create_gpt_chat_completion')
    @patch.dict('os.environ', {'FILTER_RELEVANT_FILES': 'true', 'MODEL_NAME': 'gpt-4-turbo'})
    def test_returns_unknown_on_error(self, mock_completion):
        mock_completion.side_effect = Exception("API error")
        result = describe_file(MagicMock(), "test.py", "content")
        assert result == '(unknown)'

    @patch.dict('os.environ', {'FILTER_RELEVANT_FILES': 'true', 'MODEL_NAME': 'claude-3-opus'})
    def test_claude_model_uses_haiku(self):
        with patch('utils.describe.create_gpt_chat_completion') as mock_completion:
            mock_completion.return_value = {
                'text': json.dumps({'summary': 'test', 'references': []})
            }
            describe_file(MagicMock(), "test.py", "content")
            call_kwargs = mock_completion.call_args
            assert call_kwargs[1]['model_name'] == 'anthropic/claude-3-haiku-20240307'
