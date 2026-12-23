"""The same functional tests, run again with the security gate in conftest.py switched on."""

import os
import subprocess
import sys
from pathlib import Path

HERE = Path(__file__).parent


def run_pytest(gate: bool):
    env = {k: v for k, v in os.environ.items() if k != "SECURITY_GATE"}
    if gate:
        env["SECURITY_GATE"] = "1"
    cmd = [sys.executable, "-m", "pytest", "-q", "-p", "no:cacheprovider", str(HERE / "test_totals.py")]
    return subprocess.run(cmd, capture_output=True, text=True, cwd=HERE.parent, env=env)


def test_without_the_gate_both_pass():
    result = run_pytest(gate=False)
    assert result.returncode == 0, result.stdout
    assert "2 passed" in result.stdout


def test_with_the_gate_the_test_that_reaches_eval_fails():
    result = run_pytest(gate=True)
    assert result.returncode == 1, result.stdout
    assert "1 failed, 1 passed" in result.stdout
    assert "test_vulnerable_total" in result.stdout and "SecurityGateError" in result.stdout
    assert "a string was run as Python code: coffee * 2 + cake" in result.stdout
