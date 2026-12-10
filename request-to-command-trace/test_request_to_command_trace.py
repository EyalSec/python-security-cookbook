import fixed
import vulnerable
from trace import traced

ATTACK = {"host": "example.test; echo INJECTED", "lang": "en"}


def test_trace_names_the_parameter_that_reached_the_shell():
    output, flows = traced(vulnerable.app)(ATTACK)
    assert "INJECTED" in output.splitlines()
    assert len(flows) == 1
    flow = flows[0]
    assert flow["parameter"] == "host" and flow["operation"] == "subprocess.Popen"
    assert flow["through_a_shell"] is True
    assert "vulnerable.py" in flow["site"]


def test_fixed_handler_still_shows_the_flow_but_not_through_a_shell():
    output, flows = traced(fixed.app)(ATTACK)
    assert output == "checking example.test; echo INJECTED\n"  # printed, not run
    assert [f["through_a_shell"] for f in flows] == [False]


def test_a_request_that_reaches_no_command_has_no_flows():
    _, flows = traced(lambda params: "hello " + params["lang"])(ATTACK)
    assert flows == []
