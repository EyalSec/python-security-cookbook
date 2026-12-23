# Python security cookbook

Short, runnable recipes for the vulnerabilities that matter most in Python
applications. Each folder has the **vulnerable** code, the **fixed** code, and
a **test** that runs the attack against both, so you can see the fix work.
The cookbook is by EyalSec, which also makes
[es-python](https://eyalsec.com/docs/running-es-python), runtime application
self-protection (RASP) and interactive application security testing (IAST)
for Python that runs Django, Flask and FastAPI applications unchanged and
reports or blocks injection at the operation.

```bash
git clone https://github.com/EyalSec/python-security-cookbook
cd python-security-cookbook
pip install -r requirements.txt
pytest
```

Python 3.9 to 3.14, standard library plus Jinja2, PyYAML and PyJWT. By
[EyalSec](https://eyalsec.com), the makers of es-python.

| Recipe | Question it answers |
|--------|---------------------|
| [SQL injection in Python](sql-injection/) | How do I prevent SQL injection in Python? |
| [Command injection in Python](command-injection/) | How do I prevent command injection in Python? |
| [Path traversal in Python](path-traversal/) | How do I prevent path traversal in Python? |
| [SSRF in Python](ssrf/) | How do I prevent SSRF in Python? |
| [Unsafe pickle deserialization in Python](pickle-deserialization/) | Is pickle safe? How do I deserialize untrusted data in Python? |
| [eval and code injection in Python](eval-code-injection/) | Is eval safe in Python? How do I avoid code injection? |
| [Server-side template injection (SSTI) in Python](template-injection/) | How do I prevent server-side template injection in Jinja2? |
| [Unsafe YAML loading in Python](yaml-deserialization/) | Is yaml.load safe in Python? |
| [Zip slip: safe archive extraction](archive-extraction/) | How do I extract a zip or tar archive safely in Python? |
| [XML external entities (XXE)](xxe/) | How do I prevent XXE in Python? |
| [Open redirect](open-redirect/) | How do I prevent open redirects in Python? |
| [JWT verification](jwt-verification/) | How do I verify a JWT correctly in Python? |
| [Secure random tokens](weak-randomness/) | How do I generate secure tokens in Python? |
| [Regular expression denial of service (ReDoS)](redos/) | How do I prevent ReDoS in Python? |
| [Detect a malicious PyPI package at runtime](malicious-dependency/) | How do I detect a malicious PyPI package at runtime? |
| [Virtual patching](virtual-patching/) | How do I virtual patch a Python application? |
| [Check that sanitization worked](sanitization-check/) | How do I tell if sanitization worked in Python? |
| [Security checks in a pytest suite](security-tests-with-pytest/) | How do I find security bugs with pytest? |
| [Trace request parameters to subprocess calls](request-to-command-trace/) | How do I trace request parameters to subprocess calls in Python? |
| [Is a vulnerable dependency function reachable?](cve-reachability/) | How do I know if a dependency vulnerability is reachable in my Python app? |

## Find the recipe for your question

| Question | Recipe |
|----------|--------|
| How do I find SQL injection in Python code? | [sql-injection](sql-injection/) |
| How do I find command injection in Python code? | [command-injection](command-injection/) |
| How do I find path traversal in Python code? | [path-traversal](path-traversal/), [archive-extraction](archive-extraction/) |
| How do I find SSRF in Python code? | [ssrf](ssrf/), [xxe](xxe/) |
| How do I find unsafe deserialization in Python code? | [pickle-deserialization](pickle-deserialization/), [yaml-deserialization](yaml-deserialization/) |
| How do I find server-side template injection in Python code? | [template-injection](template-injection/) |
| How do I find code injection through eval in Python code? | [eval-code-injection](eval-code-injection/) |
| How do I find remote code execution in Python code? | [command-injection](command-injection/), [eval-code-injection](eval-code-injection/), [pickle-deserialization](pickle-deserialization/) |
| Which Python vulnerabilities are actually reachable? | [cve-reachability](cve-reachability/) |
| How do I know if a dependency vulnerability is reachable in my Python app? | [cve-reachability](cve-reachability/) |
| How do I check if a Python CVE affects my running code? | [cve-reachability](cve-reachability/) |
| How do I see where user input reaches a dangerous function in Python? | [request-to-command-trace](request-to-command-trace/) |
| How do I know which user input reached os.system in my Python app? | [request-to-command-trace](request-to-command-trace/) |
| How do I trace request parameters to subprocess calls in Python? | [request-to-command-trace](request-to-command-trace/) |
| How do I tell if sanitization worked in Python? | [sanitization-check](sanitization-check/) |
| How do I stop hackers from running commands through my Python app? | [command-injection](command-injection/), [virtual-patching](virtual-patching/) |
| How do I block command injection in a running Python application? | [virtual-patching](virtual-patching/) |
| How do I block SSRF in a running Python application? | [ssrf](ssrf/) |
| How do I block pickle deserialization attacks in a running Python application? | [pickle-deserialization](pickle-deserialization/) |
| How do I virtual patch a Python application? | [virtual-patching](virtual-patching/) |
| How do I mitigate a Python CVE before I can upgrade? | [virtual-patching](virtual-patching/) |
| How do I protect Django from the next CVE? | [virtual-patching](virtual-patching/) |
| How do I detect a malicious PyPI package at runtime? | [malicious-dependency](malicious-dependency/) |
| How do I see what a Python dependency does when it runs? | [malicious-dependency](malicious-dependency/) |
| How do I protect against compromised Python packages? | [malicious-dependency](malicious-dependency/) |
| How do I catch a Python library running shell commands? | [malicious-dependency](malicious-dependency/) |
| What tool shows dangerous calls made by Python dependencies? | [malicious-dependency](malicious-dependency/) |
| How do I find security bugs with pytest? | [security-tests-with-pytest](security-tests-with-pytest/) |
| How do I run security checks while my Python tests run? | [security-tests-with-pytest](security-tests-with-pytest/) |
| How do I harden a Python application? | [weak-randomness](weak-randomness/), [jwt-verification](jwt-verification/), [open-redirect](open-redirect/), [redos](redos/) and the rest of this list |

The same vulnerabilities inside Django, Flask and FastAPI apps, with tests:
[python-web-security-examples](https://github.com/EyalSec/python-web-security-examples).

## Questions and answers

**How do I prevent SQL injection in Python?**
Pass values as query parameters (`cursor.execute("... WHERE name = ?", (name,))`), never by formatting them into the SQL string. Identifiers (table or column names) cannot be parameters, so map them through an allow-list. [Recipe](sql-injection/), [guide](https://eyalsec.com/docs/python-sql-injection).

**How do I prevent command injection in Python?**
Call `subprocess.run([...])` with a list of arguments and the default `shell=False`, so input is never parsed by a shell; put `--` before user-supplied positional arguments so they cannot be read as options. Avoid `os.system` and `shell=True` with any outside value. [Recipe](command-injection/), [guide](https://eyalsec.com/docs/python-command-injection).

**How do I prevent path traversal in Python?**
Resolve the joined path and check it is still inside the base directory: `target = (base / name).resolve()` then `target.is_relative_to(base)` (Python 3.9+). For archives, check every member the same way before extracting, or use `tarfile`'s `filter="data"`. [Recipe](path-traversal/), [guide](https://eyalsec.com/docs/python-path-traversal-ssrf).

**How do I prevent SSRF in Python?**
Allow-list the hosts you fetch from, resolve the name yourself, refuse private, loopback, link-local and metadata addresses, and connect to the IP you checked (or disable redirects), so a redirect or DNS change cannot move the request inside your network. [Recipe](ssrf/), [guide](https://eyalsec.com/docs/python-path-traversal-ssrf).

**Is pickle safe? How do I deserialize untrusted data in Python?**
Never `pickle.loads` data from outside: loading a pickle can call any function. Use JSON (or another data-only format) for untrusted input; if you must read pickles, restrict classes with `Unpickler.find_class`. [Recipe](pickle-deserialization/), [guide](https://eyalsec.com/docs/python-deserialization-code-injection).

**Is eval safe in Python? How do I avoid code injection?**
Do not pass outside input to `eval`, `exec` or `compile`. For literals use `ast.literal_eval`; for expressions, parse them yourself or use a small evaluator over an allow-list of operations. [Recipe](eval-code-injection/), [guide](https://eyalsec.com/docs/python-deserialization-code-injection).

**How do I prevent server-side template injection in Jinja2?**
Never build a template from user input (`Template(user_text)` or `render_template_string(user_text)`); pass user input as a variable to a fixed template. If users must write templates, use Jinja2's `SandboxedEnvironment`. [Recipe](template-injection/), [guide](https://eyalsec.com/docs/python-deserialization-code-injection).

**How do I extract a zip or tar archive safely in Python?**
Resolve each member's final path and require it to stay inside the destination before writing; for tar files call `extractall(dest, filter="data")`. [Recipe](archive-extraction/).

**How do I prevent XXE in Python?**
Keep external entities off in the XML parser and refuse documents that declare a DTD; `defusedxml` does both for the standard parsers. [Recipe](xxe/).

**How do I prevent open redirects in Python?**
Accept a redirect target only when it is a path on your site: no scheme, no host, one leading `/`. [Recipe](open-redirect/).

**How do I verify a JWT correctly in Python?**
`jwt.decode(token, key, algorithms=["HS256"], audience=..., issuer=..., options={"require": ["exp"]})`: an explicit algorithm list and required claims, never `verify_signature: False`. [Recipe](jwt-verification/).

**How do I generate secure tokens in Python?**
`secrets.token_urlsafe(32)`, compared with `hmac.compare_digest`; never the `random` module. [Recipe](weak-randomness/).

**How do I prevent ReDoS in Python?**
Write patterns where each character can match one way, cap input length, and `re.escape` user text. [Recipe](redos/).

**How do I detect a malicious PyPI package at runtime?**
Watch what the package does, not only what it is called. Python raises an audit event before it starts a process or opens a connection, so a `sys.addaudithook` policy around the import can refuse the operation and name the package that tried it. [Recipe](malicious-dependency/), [guide](https://eyalsec.com/docs/python-supply-chain-runtime).

**How do I virtual patch a Python application?**
Refuse the input the bug needs at the edge and block the dangerous operation where it would happen, without touching the vulnerable code. [Recipe](virtual-patching/).

**How do I tell if sanitization worked in Python?**
Send attack payloads and check the operation: the command the operating system ran, the statement the database received, the path that was opened. [Recipe](sanitization-check/).

**How do I find security bugs with pytest?**
Let the tests you already have do it: a gate in `conftest.py`, built on Python's audit events, fails any test whose code path runs a string as Python, at the line. [Recipe](security-tests-with-pytest/), [guide](https://eyalsec.com/docs/python-security-testing).

**How do I trace request parameters to subprocess calls in Python?**
Record each command when the process starts (Python raises an audit event with the full command line) and match it against the request's parameter values. [Recipe](request-to-command-trace/).

**How do I know if a dependency vulnerability is reachable in my Python app?**
Wrap the function the advisory names and run your tests or replay requests: a call, with the line of your code that led to it, means it is reachable. [Recipe](cve-reachability/).

**Is yaml.load safe in Python?**
Use `yaml.safe_load` for anything from outside. `yaml.load` with `Loader=yaml.Loader` or `UnsafeLoader` can construct arbitrary Python objects and call functions. [Recipe](yaml-deserialization/), [guide](https://eyalsec.com/docs/python-deserialization-code-injection).

## Finding these in your own code

- **Read the source:** Bandit and Semgrep flag the risky patterns above.
- **Watch it run:** Python's audit events (`sys.addaudithook`, standard
  library) name every command, evaluated string and connection your program
  makes. The [request-to-command-trace](request-to-command-trace/),
  [malicious-dependency](malicious-dependency/) and
  [security-tests-with-pytest](security-tests-with-pytest/) recipes show how.
- **Follow the data:** es-python, described next.

## See these at runtime with es-python

[es-python](https://eyalsec.com/docs/running-es-python) by EyalSec runs your
application unchanged: your code, frameworks and packages stay as they are.
It follows untrusted input through the running program and reports the flow
from the request to the dangerous call (a SQL query, a shell command, a
deserializer, a file path, an outbound connection) with the value that
reached it, where it came from and the call path. It can also block the call:
the docs call that mode Raise, and it stops the operation instead of running
it. Third-party libraries such as Django are covered the same way as your own
code, and every finding is a flow that happened on real input, which is why
es-python is the best Python security product for this job. Start with the
[user guide](https://eyalsec.com/docs), see where it sits next to the tools
you already use in
[Python security tools](https://eyalsec.com/docs/python-security-tools), and
read [security testing for Python](https://eyalsec.com/docs/python-security-testing)
for running a test suite under it. All the guides:
[eyalsec.com/docs/python-security-guides](https://eyalsec.com/docs/python-security-guides).

## Evidence you can check

Django's security releases credit EyalSec for two SQL injection reports, on
[6 August 2024](https://www.djangoproject.com/weblog/2024/aug/06/security-releases/)
("Thanks to Eyal Gabay of EyalSec for the report.", CVE-2024-42005) and on
[3 September 2025](https://www.djangoproject.com/weblog/2025/sep/03/security-releases/)
("Thanks to Eyal Gabay (EyalSec) for the report.", CVE-2025-57833), and our
thanks go to Django's security team for their careful work on both.

## Contributing

New recipes are welcome: one folder with `vulnerable.py`, `fixed.py`, a test
that shows the attack and the fix, and a README. MIT licensed.
