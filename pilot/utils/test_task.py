from unittest.mock import patch, MagicMock

from utils.task import Task


class TestTaskInit:
    def test_initial_data(self):
        task = Task()
        assert task.data['task_description'] == ''
        assert task.data['task_number'] == 0
        assert task.data['steps'] == 0
        assert task.data['iterations'] == 0
        assert task.data['debugging'] == []
        assert task.ping_extension is True


class TestTaskSet:
    def test_set_value(self):
        task = Task()
        task.set('task_description', 'Test task')
        assert task.data['task_description'] == 'Test task'

    def test_set_new_key(self):
        task = Task()
        task.set('custom_key', 42)
        assert task.data['custom_key'] == 42


class TestTaskInc:
    def test_increment_steps(self):
        task = Task()
        task.inc('steps')
        assert task.data['steps'] == 1
        task.inc('steps', 5)
        assert task.data['steps'] == 6

    @patch.object(Task, 'send')
    def test_iterations_threshold_triggers_send(self, mock_send):
        task = Task()
        from const.telemetry import LOOP_THRESHOLD
        task.data['iterations'] = LOOP_THRESHOLD
        task.inc('iterations')
        mock_send.assert_called_once()


class TestTaskStartNewTask:
    @patch.object(Task, 'send')
    def test_start_new_task(self, mock_send):
        task = Task()
        task.set('task_description', 'Old task')
        task.set('steps', 5)
        task.start_new_task('New task', 2)
        assert task.data['task_description'] == 'New task'
        assert task.data['task_number'] == 2
        assert task.data['steps'] == 0
        assert 'loopId' in task.data
        mock_send.assert_called_once_with(name='loop-end')


class TestTaskAddDebuggingTask:
    def test_add_debugging_task(self):
        task = Task()
        task.add_debugging_task(
            recursion_layer=1,
            command={'command': 'npm test'},
            user_input='yes',
            issue_description='Tests failing'
        )
        assert len(task.data['debugging']) == 1
        debug = task.data['debugging'][0]
        assert debug['recursion_layer'] == 1
        assert debug['command'] == {'command': 'npm test'}
        assert debug['user_inputs'] == ['yes']
        assert debug['issue_description'] == 'Tests failing'

    def test_add_debugging_task_no_user_input(self):
        task = Task()
        task.add_debugging_task(recursion_layer=1, user_input=None)
        assert task.data['debugging'][0]['user_inputs'] == []

    def test_add_multiple_debugging_tasks(self):
        task = Task()
        task.add_debugging_task(recursion_layer=1)
        task.add_debugging_task(recursion_layer=2)
        assert len(task.data['debugging']) == 2


class TestTaskAddUserInputToDebuggingTask:
    def test_appends_to_last_debugging_task(self):
        task = Task()
        task.add_debugging_task(recursion_layer=1, user_input='first')
        task.add_user_input_to_debugging_task('second')
        assert task.data['debugging'][-1]['user_inputs'] == ['first', 'second']

    def test_no_debugging_tasks_does_nothing(self):
        task = Task()
        task.add_user_input_to_debugging_task('input')
        assert task.data['debugging'] == []


class TestTaskClear:
    def test_clears_data(self):
        task = Task()
        task.set('task_description', 'Test')
        task.set('steps', 10)
        task.clear()
        assert task.data['task_description'] == ''
        assert task.data['steps'] == 0


class TestTaskSend:
    @patch('builtins.print')
    @patch('utils.task.trace_code_event')
    @patch('utils.task.telemetry')
    def test_send_above_threshold(self, mock_telemetry, mock_trace, mock_print):
        mock_telemetry.data = {'key': 'value'}
        mock_telemetry.telemetry_id = 'test-id'
        from const.telemetry import LOOP_THRESHOLD
        task = Task()
        task.data['iterations'] = LOOP_THRESHOLD + 1
        task.send()
        mock_trace.assert_called_once()
        args = mock_trace.call_args
        assert args[1]['name'] == 'loop-start'

    @patch('utils.task.trace_code_event')
    @patch('utils.task.telemetry')
    def test_send_below_threshold_no_trace(self, mock_telemetry, mock_trace):
        mock_telemetry.data = {}
        task = Task()
        task.data['iterations'] = 0
        task.send()
        mock_trace.assert_not_called()

    @patch('utils.task.trace_code_event')
    @patch('utils.task.telemetry')
    def test_send_force(self, mock_telemetry, mock_trace):
        mock_telemetry.data = {}
        mock_telemetry.telemetry_id = 'test-id'
        task = Task()
        task.data['iterations'] = 0
        task.send(force=True)
        mock_trace.assert_called_once()


class TestTaskExit:
    @patch.object(Task, 'send')
    def test_exit_sends_loop_end(self, mock_send):
        task = Task()
        task.exit()
        mock_send.assert_called_once_with(name='loop-end')
