"""The same functional tests, run again with the eyalsec-guard pytest plugin blocking eval/exec."""

import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent


def run_pytest(*args):
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", str(HERE / "test_totals.py"), *args]
    return subprocess.run(cmd, capture_output=True, text=True, cwd=HERE.parent)


def test_without_the_plugin_both_pass():
    result = run_pytest()
    assert result.returncode == 0, result.stdout
    assert "2 passed" in result.stdout


def test_with_the_plugin_the_test_that_reaches_eval_fails():
    result = run_pytest("--eyalsec-guard-block=code,command")
    assert result.returncode == 1, result.stdout
    assert "1 failed, 1 passed" in result.stdout
    assert "test_vulnerable_total" in result.stdout and "GuardBlocked" in result.stdout
    assert "blocked code: coffee * 2 + cake" in result.stdout


def test_report_mode_lists_the_operation_per_test():
    result = run_pytest("--eyalsec-guard")
    assert result.returncode == 0, result.stdout
    assert "1 risky operation(s) in 1 test(s)" in result.stdout
