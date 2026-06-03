from unittest.mock import patch, MagicMock

from utils.exit import (
    send_feedback,
    trace_code_event,
    get_path_id,
    ask_user_feedback,
    ask_user_email,
    exit_gpt_pilot,
)


class TestSendFeedback:
    @patch('utils.exit.requests.post')
    def test_send_feedback_success(self, mock_post):
        mock_post.return_value = MagicMock(status_code=200)
        send_feedback("Great app!", "path-123")
        mock_post.assert_called_once()
        call_kwargs = mock_post.call_args
        assert call_kwargs[1]['json']['data'] == "Great app!"
        assert call_kwargs[1]['json']['pathId'] == "path-123"
        assert call_kwargs[1]['json']['event'] == "pilot-feedback"

    @patch('utils.exit.requests.post')
    def test_send_feedback_handles_error(self, mock_post, capsys):
        import requests as req
        mock_post.side_effect = req.RequestException("Network error")
        send_feedback("feedback", "path-123")
        captured = capsys.readouterr()
        assert "Failed to send feedback" in captured.out


class TestTraceCodeEvent:
    @patch('utils.exit.requests.post')
    @patch('utils.exit.telemetry')
    def test_trace_code_event_success(self, mock_telemetry, mock_post):
        mock_telemetry.telemetry_id = "test-id"
        mock_post.return_value = MagicMock(status_code=200)
        trace_code_event("test-event", {"key": "value"})
        mock_post.assert_called_once()
        call_kwargs = mock_post.call_args
        assert call_kwargs[1]['json']['event'] == "trace-test-event"
        assert call_kwargs[1]['json']['data'] == {"key": "value"}

    @patch('utils.exit.requests.post')
    @patch('utils.exit.telemetry')
    def test_trace_code_event_swallows_exception(self, mock_telemetry, mock_post):
        mock_telemetry.telemetry_id = "test-id"
        mock_post.side_effect = Exception("Network error")
        # Should not raise
        trace_code_event("test-event", {"key": "value"})


class TestGetPathId:
    @patch('utils.exit.telemetry')
    def test_returns_telemetry_id(self, mock_telemetry):
        mock_telemetry.telemetry_id = "test-id-123"
        assert get_path_id() == "test-id-123"


class TestAskUserFeedback:
    @patch('utils.exit.send_feedback')
    @patch('utils.exit.ask_user')
    @patch('utils.exit.telemetry')
    def test_collects_and_sends_feedback(self, mock_telemetry, mock_ask_user, mock_send_feedback):
        mock_ask_user.return_value = "Very useful!"
        project = MagicMock()
        ask_user_feedback(project, "path-123", ask_feedback=True)
        mock_ask_user.assert_called_once()
        mock_send_feedback.assert_called_once_with("Very useful!", "path-123")
        mock_telemetry.set.assert_called_once_with("user_feedback", "Very useful!")

    @patch('utils.exit.send_feedback')
    @patch('utils.exit.ask_user')
    def test_no_feedback_when_empty(self, mock_ask_user, mock_send_feedback):
        mock_ask_user.return_value = ""
        project = MagicMock()
        ask_user_feedback(project, "path-123", ask_feedback=True)
        mock_send_feedback.assert_not_called()

    @patch('utils.exit.send_feedback')
    @patch('utils.exit.ask_user')
    def test_no_prompt_when_ask_false(self, mock_ask_user, mock_send_feedback):
        project = MagicMock()
        ask_user_feedback(project, "path-123", ask_feedback=False)
        mock_ask_user.assert_not_called()
        mock_send_feedback.assert_not_called()


class TestAskUserEmail:
    @patch('utils.exit.ask_user')
    @patch('utils.exit.telemetry')
    def test_returns_true_when_email_provided(self, mock_telemetry, mock_ask_user):
        mock_ask_user.return_value = "user@example.com"
        project = MagicMock()
        result = ask_user_email(project)
        assert result is True
        mock_telemetry.set.assert_called_with("user_contact", "user@example.com")

    @patch('utils.exit.ask_user')
    @patch('utils.exit.telemetry')
    def test_returns_false_when_empty(self, mock_telemetry, mock_ask_user):
        mock_ask_user.return_value = ""
        project = MagicMock()
        result = ask_user_email(project)
        assert result is False

    @patch('utils.exit.ask_user')
    def test_returns_false_on_keyboard_interrupt(self, mock_ask_user):
        mock_ask_user.side_effect = KeyboardInterrupt()
        project = MagicMock()
        result = ask_user_email(project)
        assert result is False


class TestExitGptPilot:
    @patch('builtins.print')
    @patch('utils.exit.telemetry')
    @patch('utils.exit.ask_user_email')
    @patch('utils.exit.ask_to_store_prompt')
    @patch('utils.exit.terminate_running_processes')
    def test_exit_with_feedback(self, mock_terminate, mock_store, mock_email, mock_telemetry, mock_print):
        mock_telemetry.telemetry_id = "test-id"
        project = MagicMock()
        project.command_runs_count = 5
        project.user_inputs_count = 3
        exit_gpt_pilot(project, ask_feedback=True)
        mock_terminate.assert_called_once()
        mock_store.assert_called_once()
        mock_email.assert_called_once()
        mock_telemetry.send.assert_called_once()

    @patch('builtins.print')
    @patch('utils.exit.telemetry')
    @patch('utils.exit.ask_user_email')
    @patch('utils.exit.ask_to_store_prompt')
    @patch('utils.exit.terminate_running_processes')
    def test_exit_without_feedback(self, mock_terminate, mock_store, mock_email, mock_telemetry, mock_print):
        mock_telemetry.telemetry_id = "test-id"
        project = MagicMock()
        project.command_runs_count = 0
        project.user_inputs_count = 0
        exit_gpt_pilot(project, ask_feedback=False)
        mock_terminate.assert_called_once()
        mock_store.assert_not_called()
        mock_email.assert_not_called()

    @patch('builtins.print')
    @patch('utils.exit.telemetry')
    @patch('utils.exit.ask_user_email')
    @patch('utils.exit.ask_to_store_prompt')
    @patch('utils.exit.terminate_running_processes')
    def test_exit_with_none_project(self, mock_terminate, mock_store, mock_email, mock_telemetry, mock_print):
        mock_telemetry.telemetry_id = "test-id"
        exit_gpt_pilot(None, ask_feedback=False)
        mock_telemetry.set.assert_any_call("num_commands", 0)
        mock_telemetry.set.assert_any_call("num_inputs", 0)
