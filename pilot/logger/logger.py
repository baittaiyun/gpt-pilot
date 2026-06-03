import os
import re
import logging


def setup_logger():
    # Create a custom format for your logs
    log_format = "%(asctime)s [%(filename)s:%(lineno)s - %(funcName)20s() ] %(levelname)s: %(message)s"

    # Create a log handler for file output
    file_handler = logging.FileHandler(
        filename=os.path.join(os.path.dirname(__file__), 'debug.log'),
        mode='w',
        encoding='utf-8',
    )

    # Apply the custom format to the handler
    formatter = logging.Formatter(log_format)
    file_handler.setFormatter(formatter)
    # file_handler.addFilter(lambda record: record.levelno <= logging.INFO)
    file_handler.addFilter(filter_sensitive_fields)

    # Create a logger and add the handler
    logger = logging.getLogger()
    logger.addHandler(file_handler)

    if os.getenv('DEBUG') == 'true':
        logger.setLevel(logging.DEBUG)
    else:
        logger.setLevel(logging.INFO)

    return logger


sensitive_fields = [
    '--api-key', 'password',
    'OPENAI_API_KEY', 'AZURE_API_KEY', 'OPENROUTER_API_KEY', 'ANTHROPIC_API_KEY',
    'api_key', 'api-key', 'secret', 'token', 'authorization',
]


_sensitive_fields_lower = [f.lower() for f in sensitive_fields]


def filter_sensitive_fields(record):
    if isinstance(record.args, dict):
        args = record.args.copy()
        for key in list(args.keys()):
            if key.lower() in _sensitive_fields_lower:
                args[key] = '*****'
        record.args = args

    elif isinstance(record.args, tuple):
        args_list = list(record.args)
        args_list = [
            '*****' if isinstance(arg, str) and arg.lower() in _sensitive_fields_lower else arg
            for arg in args_list
        ]
        record.args = tuple(args_list)

    # Remove ANSI escape sequences - colours & bold
    # Peewee passes a tuple as record.msg
    if isinstance(record.msg, str):
        record.msg = re.sub(r'\x1B(?:[@-Z\\-_]|\[[0-?]*[ -/]*[@-~])', '', record.msg)

    return True


logger = setup_logger()
