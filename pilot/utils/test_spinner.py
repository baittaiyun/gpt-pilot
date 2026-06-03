from unittest.mock import patch, MagicMock

from utils.spinner import spinner_start, spinner_stop


class TestSpinnerStart:
    @patch('utils.spinner.yaspin')
    def test_returns_started_spinner(self, mock_yaspin):
        mock_spinner = MagicMock()
        mock_yaspin.return_value = mock_spinner

        result = spinner_start("Loading...")
        mock_spinner.start.assert_called_once()
        assert result is mock_spinner

    @patch('utils.spinner.yaspin')
    def test_default_text(self, mock_yaspin):
        mock_spinner = MagicMock()
        mock_yaspin.return_value = mock_spinner

        spinner_start()
        mock_yaspin.assert_called_once()
        args, kwargs = mock_yaspin.call_args
        assert kwargs.get('text', args[1] if len(args) > 1 else None) == "Processing..."


class TestSpinnerStop:
    def test_stop_with_spinner(self):
        mock_spinner = MagicMock()
        spinner_stop(mock_spinner)
        mock_spinner.stop.assert_called_once()

    def test_stop_with_none(self):
        spinner_stop(None)
