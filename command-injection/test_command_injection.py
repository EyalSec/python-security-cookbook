import pytest
import vulnerable, fixed


def test_vulnerable_runs_the_injected_command(tmp_path):
    marker = tmp_path / "injected"
    vulnerable.ping(f"127.0.0.1; touch {marker}")
    assert marker.exists()  # the shell ran the second command


def test_fixed_rejects_the_attack(tmp_path):
    marker = tmp_path / "injected"
    with pytest.raises(ValueError):
        fixed.ping(f"127.0.0.1; touch {marker}")
    assert not marker.exists()
