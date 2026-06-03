from unittest.mock import patch, MagicMock

from prompts.prompts import (
    ask_for_app_type,
    generate_messages_from_custom_conversation,
)


class TestAskForAppType:
    def test_returns_app(self):
        result = ask_for_app_type()
        assert result == 'App'


class TestGenerateMessagesFromCustomConversation:
    @patch('prompts.prompts.get_sys_message')
    def test_basic_conversation(self, mock_get_sys_message):
        mock_get_sys_message.return_value = {"role": "system", "content": "You are a product_owner"}
        messages = ["User msg 1", "Assistant msg 1", "User msg 2"]
        result = generate_messages_from_custom_conversation('product_owner', messages)

        assert len(result) == 4
        assert result[0] == {"role": "system", "content": "You are a product_owner"}
        assert result[1] == {"role": "user", "content": "User msg 1"}
        assert result[2] == {"role": "assistant", "content": "Assistant msg 1"}
        assert result[3] == {"role": "user", "content": "User msg 2"}

    @patch('prompts.prompts.get_sys_message')
    def test_custom_start_role(self, mock_get_sys_message):
        mock_get_sys_message.return_value = {"role": "system", "content": "System"}
        messages = ["Assistant msg", "User msg"]
        result = generate_messages_from_custom_conversation('architect', messages, start_role='assistant')

        assert result[1] == {"role": "assistant", "content": "Assistant msg"}
        assert result[2] == {"role": "user", "content": "User msg"}

    @patch('prompts.prompts.get_sys_message')
    def test_empty_messages(self, mock_get_sys_message):
        mock_get_sys_message.return_value = {"role": "system", "content": "System"}
        result = generate_messages_from_custom_conversation('product_owner', [])

        assert len(result) == 1
        assert result[0]['role'] == 'system'

    @patch('prompts.prompts.get_sys_message')
    def test_single_message(self, mock_get_sys_message):
        mock_get_sys_message.return_value = {"role": "system", "content": "System"}
        result = generate_messages_from_custom_conversation('tech_lead', ["Only message"])

        assert len(result) == 2
        assert result[1] == {"role": "user", "content": "Only message"}
