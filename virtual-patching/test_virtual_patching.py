import pytest

import fixed
import vulnerable

ATTACK = "photo.png; echo INJECTED-$((40+2))"


@pytest.fixture(autouse=True)
def patch_off_after_each_test():
    yield
    fixed.remove_virtual_patch()


def test_vulnerable_library_runs_the_injected_command():
    assert "INJECTED-42" in vulnerable.handle_upload(ATTACK)


def test_edge_rule_refuses_the_attack_before_the_library_sees_it():
    with pytest.raises(ValueError):
        fixed.handle_upload(ATTACK)
    assert "converting photo.png" in vulnerable.handle_upload("photo.png")


def test_operation_rule_blocks_the_shell_even_when_the_edge_rule_is_bypassed():
    fixed.install_virtual_patch()
    # another code path reaches the same library without the edge check
    with pytest.raises(fixed.VirtualPatchBlocked, match="INJECTED"):
        vulnerable.handle_upload(ATTACK)
    # the command the library legitimately runs still works under the patch
    assert "converting photo.png" in vulnerable.handle_upload("photo.png")
