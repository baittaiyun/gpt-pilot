from unittest.mock import patch, MagicMock

from utils.custom_print import get_custom_print


class TestGetCustomPrint:
    def test_local_print_when_no_ipc(self):
        local_print, ipc_client = get_custom_print({})
        assert ipc_client is None
        assert callable(local_print)

    def test_local_print_outputs(self, capsys):
        local_print, _ = get_custom_print({})
        local_print("Hello world")
        captured = capsys.readouterr()
        assert "Hello world" in captured.out

    def test_local_print_ignores_type_kwarg(self, capsys):
        local_print, _ = get_custom_print({})
        local_print("test", type='verbose')
        captured = capsys.readouterr()
        assert "test" in captured.out

    def test_local_print_ignores_category_kwarg(self, capsys):
        local_print, _ = get_custom_print({})
        local_print("test", category='info')
        captured = capsys.readouterr()
        assert "test" in captured.out

    @patch('utils.custom_print.IPCClient')
    def test_external_print_when_ipc_port(self, mock_ipc_cls):
        mock_ipc = MagicMock()
        mock_ipc_cls.return_value = mock_ipc

        print_fn, ipc_client = get_custom_print({'--external-log-process-port': '5000'})
        assert ipc_client is mock_ipc
        assert callable(print_fn)

    @patch('utils.custom_print.IPCClient')
    def test_external_print_sends_data(self, mock_ipc_cls):
        mock_ipc = MagicMock()
        mock_ipc_cls.return_value = mock_ipc

        print_fn, _ = get_custom_print({'--external-log-process-port': '5000'})
        print_fn("Hello")
        mock_ipc.send.assert_called_once()
        sent_data = mock_ipc.send.call_args[0][0]
        assert sent_data['content'] == 'Hello'
