import json
from unittest.mock import patch, MagicMock, call

from helpers.ipc import IPCClient


class TestIPCClientInit:
    @patch('helpers.ipc.socket.socket')
    def test_successful_connection(self, mock_socket_cls):
        mock_socket = MagicMock()
        mock_socket_cls.return_value = mock_socket
        client = IPCClient(5000)
        mock_socket.connect.assert_called_once_with(('localhost', 5000))
        assert client.client is mock_socket

    @patch('helpers.ipc.socket.socket')
    def test_connection_refused(self, mock_socket_cls):
        mock_socket = MagicMock()
        mock_socket.connect.side_effect = ConnectionRefusedError()
        mock_socket_cls.return_value = mock_socket
        client = IPCClient(5000)
        assert client.client is None

    @patch('helpers.ipc.socket.socket')
    def test_port_string_conversion(self, mock_socket_cls):
        mock_socket = MagicMock()
        mock_socket_cls.return_value = mock_socket
        client = IPCClient("8080")
        mock_socket.connect.assert_called_once_with(('localhost', 8080))


class TestIPCClientHandleRequest:
    @patch('helpers.ipc.socket.socket')
    def test_echoes_back_content(self, mock_socket_cls):
        mock_socket_cls.return_value = MagicMock()
        client = IPCClient(5000)
        result = client.handle_request("test message")
        assert result == "test message"


class TestIPCClientListen:
    @patch('helpers.ipc.socket.socket')
    def test_listen_with_no_client(self, mock_socket_cls, capsys):
        mock_socket = MagicMock()
        mock_socket.connect.side_effect = ConnectionRefusedError()
        mock_socket_cls.return_value = mock_socket
        client = IPCClient(5000)
        result = client.listen()
        assert result is None
        captured = capsys.readouterr()
        assert "Not connected" in captured.out

    @patch('helpers.ipc.socket.socket')
    def test_listen_returns_response_content(self, mock_socket_cls):
        mock_socket = MagicMock()
        mock_socket_cls.return_value = mock_socket
        client = IPCClient(5000)
        response = json.dumps({"type": "response", "content": "hello"}).encode()
        mock_socket.recv.return_value = response
        result = client.listen()
        assert result == "hello"


class TestIPCClientSend:
    @patch('helpers.ipc.socket.socket')
    def test_send_with_connected_client(self, mock_socket_cls):
        mock_socket = MagicMock()
        mock_socket_cls.return_value = mock_socket
        client = IPCClient(5000)
        data = {"type": "message", "content": "hello"}
        client.send(data)
        assert mock_socket.sendall.call_count == 2

    @patch('helpers.ipc.socket.socket')
    def test_send_with_no_client(self, mock_socket_cls):
        mock_socket = MagicMock()
        mock_socket.connect.side_effect = ConnectionRefusedError()
        mock_socket_cls.return_value = mock_socket
        client = IPCClient(5000)
        client.send({"type": "test"})
        # Should not raise, sendall should not be called
        mock_socket.sendall.assert_not_called()

    @patch('helpers.ipc.socket.socket')
    def test_send_serializes_data(self, mock_socket_cls):
        mock_socket = MagicMock()
        mock_socket_cls.return_value = mock_socket
        client = IPCClient(5000)
        data = {"key": "value"}
        client.send(data)
        # Second call is the serialized data
        serialized = json.dumps(data)
        second_call_arg = mock_socket.sendall.call_args_list[1][0][0]
        assert second_call_arg == serialized.encode('utf-8')
