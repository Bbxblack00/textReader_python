import logging
import threading
import time
import pytest
from piper_reader.utils import log_call, threaded, setup_logging


def test_log_call_returns_value():
    @log_call
    def add(a, b):
        return a + b
    assert add(2, 3) == 5


def test_log_call_propagates_exception():
    @log_call
    def boom():
        raise ValueError("test error")
    with pytest.raises(ValueError, match="test error"):
        boom()


def test_log_call_preserves_name():
    @log_call
    def my_function():
        pass
    assert my_function.__name__ == "my_function"


def test_log_call_logs_entry_exit(caplog):
    @log_call
    def greet():
        return "ciao"
    with caplog.at_level(logging.DEBUG):
        greet()
    messages = caplog.messages
    assert any("ENTER" in m and "greet" in m for m in messages)
    assert any("EXIT"  in m and "greet" in m for m in messages)


def test_threaded_runs_in_background():
    results = []

    @threaded
    def worker():
        time.sleep(0.05)
        results.append(threading.current_thread().name)

    worker()
    time.sleep(0.15)
    assert len(results) == 1
    assert results[0] != threading.main_thread().name


def test_threaded_returns_none():
    @threaded
    def noop():
        return 42
    assert noop() is None


def test_setup_logging_does_not_crash():
    setup_logging(debug=False)
    setup_logging(debug=True)


def test_setup_logging_sets_level():
    root = logging.getLogger()
    root.handlers.clear()
    setup_logging(debug=True)
    assert root.level <= logging.DEBUG
