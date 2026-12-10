"""Which request parameter reached which command.

Wrap a request handler with ``traced(handler)``. While a request is handled,
every command, evaluated string and connection eyalsec-guard records is
compared with the request's parameter values; a record that contains one is a
flow from that parameter to that operation.
"""

import eyalsec_guard


def traced(handler):
    def wrapper(params: dict):
        flows = []

        def on_event(event):
            for name, value in params.items():
                if value and str(value) in event.detail:
                    flows.append({
                        "parameter": name,
                        "value": str(value),
                        "operation": event.event,       # subprocess.Popen, os.system, ...
                        "detail": event.detail,         # the command that ran
                        "through_a_shell": event.detail.startswith(("/bin/sh -c", "sh -c")),
                        "site": event.site,             # file:line of your code
                    })

        eyalsec_guard.install(sink=on_event)
        try:
            return handler(params), flows
        finally:
            eyalsec_guard.uninstall()

    return wrapper
