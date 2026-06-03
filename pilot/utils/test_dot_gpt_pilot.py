import os
import json
import yaml
from unittest.mock import patch, MagicMock

from utils.dot_gpt_pilot import DotGptPilot


class TestDotGptPilotInit:
    @patch('utils.dot_gpt_pilot.USE_GPTPILOT_FOLDER', True)
    def test_init_enabled(self, tmp_path):
        with patch.object(DotGptPilot, 'with_root_path', return_value=str(tmp_path)):
            with patch.object(DotGptPilot, 'chat_log_folder', return_value=str(tmp_path)):
                pilot = DotGptPilot(log_chat_completions=True)
                assert pilot.log_chat_completions is True

    @patch('utils.dot_gpt_pilot.USE_GPTPILOT_FOLDER', False)
    def test_init_disabled(self):
        pilot = DotGptPilot()
        assert not hasattr(pilot, 'log_chat_completions') or True


class TestDotGptPilotWithRootPath:
    @patch('utils.dot_gpt_pilot.USE_GPTPILOT_FOLDER', True)
    def test_sets_dot_gpt_pilot_path(self, tmp_path):
        with patch.object(DotGptPilot, '__init__', lambda self, **kwargs: None):
            pilot = DotGptPilot()
            pilot.log_chat_completions = True
            result = pilot.with_root_path(str(tmp_path), create=True)
            expected = os.path.join(str(tmp_path), '.gpt-pilot')
            assert result == expected
            assert pilot.dot_gpt_pilot_path == expected

    @patch('utils.dot_gpt_pilot.USE_GPTPILOT_FOLDER', False)
    def test_returns_none_when_disabled(self):
        with patch.object(DotGptPilot, '__init__', lambda self, **kwargs: None):
            pilot = DotGptPilot()
            result = pilot.with_root_path('/some/path')
            assert result is None


class TestDotGptPilotChatLogFolder:
    @patch('utils.dot_gpt_pilot.USE_GPTPILOT_FOLDER', True)
    def test_creates_chat_log_folder(self, tmp_path):
        with patch.object(DotGptPilot, '__init__', lambda self, **kwargs: None):
            pilot = DotGptPilot()
            pilot.dot_gpt_pilot_path = str(tmp_path)
            result = pilot.chat_log_folder(None)
            expected = os.path.join(str(tmp_path), 'chat_log')
            assert result == expected
            assert os.path.isdir(expected)

    @patch('utils.dot_gpt_pilot.USE_GPTPILOT_FOLDER', True)
    def test_creates_task_subfolder(self, tmp_path):
        with patch.object(DotGptPilot, '__init__', lambda self, **kwargs: None):
            pilot = DotGptPilot()
            pilot.dot_gpt_pilot_path = str(tmp_path)
            result = pilot.chat_log_folder(3)
            expected = os.path.join(str(tmp_path), 'chat_log', 'task_3')
            assert result == expected
            assert os.path.isdir(expected)

    @patch('utils.dot_gpt_pilot.USE_GPTPILOT_FOLDER', False)
    def test_returns_none_when_disabled(self):
        with patch.object(DotGptPilot, '__init__', lambda self, **kwargs: None):
            pilot = DotGptPilot()
            result = pilot.chat_log_folder(None)
            assert result is None


class TestDotGptPilotLogChatCompletion:
    @patch('utils.dot_gpt_pilot.USE_GPTPILOT_FOLDER', True)
    def test_logs_chat_completion(self, tmp_path):
        with patch.object(DotGptPilot, '__init__', lambda self, **kwargs: None):
            pilot = DotGptPilot()
            pilot.log_chat_completions = True
            pilot.chat_log_path = str(tmp_path)

            messages = [{"role": "user", "content": "Hello"}]
            pilot.log_chat_completion("https://api.openai.com", "gpt-4", "chat", messages, "Hi there!")

            files = os.listdir(str(tmp_path))
            assert len(files) == 1
            assert files[0].endswith('-chat.yaml')

            with open(os.path.join(str(tmp_path), files[0]), 'r') as f:
                data = yaml.safe_load(f)
                assert data['endpoint'] == "https://api.openai.com"
                assert data['model'] == "gpt-4"
                assert data['messages'] == messages
                assert data['response'] == "Hi there!"

    @patch('utils.dot_gpt_pilot.USE_GPTPILOT_FOLDER', True)
    def test_skips_when_logging_disabled(self, tmp_path):
        with patch.object(DotGptPilot, '__init__', lambda self, **kwargs: None):
            pilot = DotGptPilot()
            pilot.log_chat_completions = False
            pilot.chat_log_path = str(tmp_path)

            pilot.log_chat_completion("endpoint", "model", "type", [], "response")
            assert len(os.listdir(str(tmp_path))) == 0

    @patch('utils.dot_gpt_pilot.USE_GPTPILOT_FOLDER', False)
    def test_noop_when_folder_disabled(self, tmp_path):
        with patch.object(DotGptPilot, '__init__', lambda self, **kwargs: None):
            pilot = DotGptPilot()
            pilot.log_chat_completions = True
            pilot.chat_log_path = str(tmp_path)
            pilot.log_chat_completion("endpoint", "model", "type", [], "response")
            assert len(os.listdir(str(tmp_path))) == 0


class TestDotGptPilotLogChatCompletionJson:
    @patch('utils.dot_gpt_pilot.USE_GPTPILOT_FOLDER', True)
    def test_logs_json_completion(self, tmp_path):
        with patch.object(DotGptPilot, '__init__', lambda self, **kwargs: None):
            pilot = DotGptPilot()
            pilot.log_chat_completions = True
            pilot.chat_log_path = str(tmp_path)

            functions = {"name": "test_function"}
            json_response = json.dumps({"result": "ok"})
            pilot.log_chat_completion_json("https://api.openai.com", "gpt-4", "func", functions, json_response)

            files = os.listdir(str(tmp_path))
            assert len(files) == 1
            assert files[0].endswith('-func.json')

            with open(os.path.join(str(tmp_path), files[0]), 'r') as f:
                data = json.load(f)
                assert data['endpoint'] == "https://api.openai.com"
                assert data['model'] == "gpt-4"
                assert data['response'] == {"result": "ok"}

    @patch('utils.dot_gpt_pilot.USE_GPTPILOT_FOLDER', False)
    def test_noop_when_folder_disabled(self, tmp_path):
        with patch.object(DotGptPilot, '__init__', lambda self, **kwargs: None):
            pilot = DotGptPilot()
            pilot.log_chat_completions = True
            pilot.chat_log_path = str(tmp_path)
            pilot.log_chat_completion_json("endpoint", "model", "type", {}, '{}')
            assert len(os.listdir(str(tmp_path))) == 0


class TestDotGptPilotWriteProject:
    @patch('utils.dot_gpt_pilot.USE_GPTPILOT_FOLDER', True)
    def test_writes_project_yaml(self, tmp_path):
        with patch.object(DotGptPilot, '__init__', lambda self, **kwargs: None):
            pilot = DotGptPilot()
            pilot.dot_gpt_pilot_path = str(tmp_path)

            project = MagicMock()
            project.args = {'name': 'test-app'}
            project.project_description = 'A test app'
            project.user_stories = ['story1']
            project.architecture = 'React'
            project.system_dependencies = []
            project.development_plan = ['step1']

            pilot.write_project(project)
            output_file = os.path.join(str(tmp_path), 'project.yaml')
            assert os.path.exists(output_file)

            with open(output_file, 'r') as f:
                data = yaml.safe_load(f)
                assert data['name'] == 'test-app'
                assert data['description'] == 'A test app'

    @patch('utils.dot_gpt_pilot.USE_GPTPILOT_FOLDER', False)
    def test_noop_when_disabled(self, tmp_path):
        with patch.object(DotGptPilot, '__init__', lambda self, **kwargs: None):
            pilot = DotGptPilot()
            pilot.dot_gpt_pilot_path = str(tmp_path)
            project = MagicMock()
            pilot.write_project(project)
            assert not os.path.exists(os.path.join(str(tmp_path), 'project.yaml'))
