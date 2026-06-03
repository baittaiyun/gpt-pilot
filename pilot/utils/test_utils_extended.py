import datetime
import uuid

from utils.utils import (
    capitalize_first_word_with_underscores,
    find_role_from_step,
    get_os_info,
    array_of_objects_to_string,
    hash_data,
    replace_functions,
    fix_json,
    fix_json_newlines,
    clean_filename,
    json_serial,
    remove_lines_with_string,
    step_already_finished,
    generate_app_data,
)


class TestCapitalizeFirstWordWithUnderscores:
    def test_single_word(self):
        assert capitalize_first_word_with_underscores("hello") == "Hello"

    def test_multiple_words(self):
        assert capitalize_first_word_with_underscores("hello_world") == "Hello_world"

    def test_already_capitalized(self):
        assert capitalize_first_word_with_underscores("Hello_world") == "Hello_world"

    def test_all_caps(self):
        assert capitalize_first_word_with_underscores("HELLO_WORLD") == "Hello_WORLD"

    def test_empty_string(self):
        assert capitalize_first_word_with_underscores("") == ""


class TestFindRoleFromStep:
    def test_product_owner_steps(self):
        assert find_role_from_step('project_description') == 'product_owner'
        assert find_role_from_step('user_stories') == 'product_owner'
        assert find_role_from_step('user_tasks') == 'product_owner'

    def test_architect_step(self):
        assert find_role_from_step('architecture') == 'architect'

    def test_tech_lead_step(self):
        assert find_role_from_step('development_planning') == 'tech_lead'

    def test_full_stack_developer_step(self):
        assert find_role_from_step('coding') == 'full_stack_developer'

    def test_dev_ops_step(self):
        assert find_role_from_step('environment_setup') == 'dev_ops'

    def test_unknown_step(self):
        assert find_role_from_step('nonexistent') == 'product_owner'


class TestGetOsInfo:
    def test_returns_string(self):
        result = get_os_info()
        assert isinstance(result, str)
        assert "OS:" in result


class TestArrayOfObjectsToString:
    def test_basic_dict(self):
        result = array_of_objects_to_string({"key1": "value1", "key2": "value2"})
        assert "key1: value1" in result
        assert "key2: value2" in result

    def test_empty_dict(self):
        assert array_of_objects_to_string({}) == ""

    def test_single_item(self):
        assert array_of_objects_to_string({"name": "test"}) == "name: test"


class TestReplaceFunction:
    def test_replaces_functions(self):
        data = {"key": lambda x: x}
        result = replace_functions(data)
        assert result == {"key": "function"}

    def test_nested_dict(self):
        data = {"a": {"b": lambda: None}}
        result = replace_functions(data)
        assert result == {"a": {"b": "function"}}

    def test_list_with_functions(self):
        data = [lambda: None, 1, "two"]
        result = replace_functions(data)
        assert result == ["function", 1, "two"]

    def test_no_functions(self):
        data = {"a": 1, "b": [2, 3]}
        result = replace_functions(data)
        assert result == {"a": 1, "b": [2, 3]}

    def test_scalar_value(self):
        assert replace_functions(42) == 42
        assert replace_functions("hello") == "hello"


class TestHashData:
    def test_consistent_hash(self):
        data = {"key": "value"}
        assert hash_data(data) == hash_data(data)

    def test_different_data_different_hash(self):
        assert hash_data({"a": 1}) != hash_data({"a": 2})

    def test_order_independent(self):
        assert hash_data({"a": 1, "b": 2}) == hash_data({"b": 2, "a": 1})

    def test_with_callable(self):
        data = {"fn": lambda: None, "value": 1}
        result = hash_data(data)
        assert isinstance(result, str)
        assert len(result) == 64  # SHA-256 hex digest length


class TestFixJson:
    def test_replaces_true(self):
        assert "true" in fix_json('{"key": True}')

    def test_replaces_false(self):
        assert "false" in fix_json('{"key": False}')

    def test_no_change_needed(self):
        s = '{"key": "value"}'
        assert fix_json(s) == s


class TestFixJsonNewlines:
    def test_newlines_inside_strings(self):
        result = fix_json_newlines('{"key": "line1\nline2"}')
        assert '\\n' in result

    def test_no_strings(self):
        s = '{"key": 123}'
        assert fix_json_newlines(s) == s


class TestCleanFilename:
    def test_removes_invalid_chars(self):
        assert clean_filename('file<>:"/\\|?*.txt') == "file.txt"

    def test_replaces_spaces(self):
        assert clean_filename("my file name.txt") == "my_file_name.txt"

    def test_clean_filename_unchanged(self):
        assert clean_filename("valid_filename.txt") == "valid_filename.txt"


class TestJsonSerial:
    def test_datetime(self):
        dt = datetime.datetime(2024, 1, 15, 10, 30, 0)
        result = json_serial(dt)
        assert result == "2024-01-15T10:30:00"

    def test_date(self):
        d = datetime.date(2024, 1, 15)
        result = json_serial(d)
        assert result == "2024-01-15"

    def test_uuid(self):
        test_uuid = uuid.UUID("12345678-1234-5678-1234-567812345678")
        result = json_serial(test_uuid)
        assert result == "12345678-1234-5678-1234-567812345678"

    def test_other(self):
        assert json_serial(42) == "42"
        assert json_serial([1, 2]) == "[1, 2]"


class TestRemoveLinesWithString:
    def test_removes_matching_lines(self):
        content = "line1\nremove this line\nline3"
        result = remove_lines_with_string(content, "remove this")
        assert result == "line1\nline3"

    def test_case_insensitive(self):
        content = "Hello World\nbye world"
        result = remove_lines_with_string(content, "hello")
        assert result == "bye world"

    def test_no_match(self):
        content = "line1\nline2"
        result = remove_lines_with_string(content, "nonexistent")
        assert result == content

    def test_empty_content(self):
        assert remove_lines_with_string("", "match") == ""


class TestGenerateAppData:
    def test_basic(self):
        args = {'app_id': '123', 'app_type': 'Web App', 'extra': 'ignored'}
        result = generate_app_data(args)
        assert result == {'app_id': '123', 'app_type': 'Web App'}


class TestStepAlreadyFinished:
    def test_updates_args_and_prints(self, capsys):
        args = {'existing': 'value'}
        step = {
            'step': 'architecture',
            'app_data': {'new_key': 'new_value'}
        }
        step_already_finished(args, step)
        assert args['new_key'] == 'new_value'
        assert args['existing'] == 'value'
        captured = capsys.readouterr()
        assert "Architecture" in captured.out
