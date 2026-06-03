import os
import re
import uuid
from unittest.mock import patch, MagicMock

from utils.arguments import get_email, username_to_uuid


class TestUsernameToUuid:
    def test_returns_valid_uuid(self):
        result = username_to_uuid("testuser")
        parsed = uuid.UUID(result)
        assert str(parsed) == result

    def test_consistent_output(self):
        assert username_to_uuid("user1") == username_to_uuid("user1")

    def test_different_users_different_uuids(self):
        assert username_to_uuid("user1") != username_to_uuid("user2")

    def test_empty_string(self):
        result = username_to_uuid("")
        parsed = uuid.UUID(result)
        assert str(parsed) == result


class TestGetEmail:
    @patch('builtins.open', create=True)
    @patch('os.path.exists', return_value=True)
    def test_extracts_email_from_gitconfig(self, mock_exists, mock_open):
        mock_open.return_value.__enter__ = lambda self: self
        mock_open.return_value.__exit__ = MagicMock(return_value=False)
        mock_open.return_value.read = MagicMock(return_value='[user]\n\temail = test@example.com\n\tname = Test')
        result = get_email()
        assert result == "test@example.com"

    @patch('os.path.exists', return_value=False)
    def test_returns_uuid_when_no_gitconfig(self, mock_exists):
        result = get_email()
        # Should be a valid UUID
        parsed = uuid.UUID(result)
        assert str(parsed) == result

    @patch('builtins.open', create=True)
    @patch('os.path.exists', return_value=True)
    def test_returns_uuid_when_no_email_in_gitconfig(self, mock_exists, mock_open):
        mock_open.return_value.__enter__ = lambda self: self
        mock_open.return_value.__exit__ = MagicMock(return_value=False)
        mock_open.return_value.read = MagicMock(return_value='[user]\n\tname = Test')
        result = get_email()
        parsed = uuid.UUID(result)
        assert str(parsed) == result
