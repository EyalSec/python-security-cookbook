# Python security cookbook

Short, runnable recipes for the vulnerabilities that matter most in Python
applications. Each folder has the **vulnerable** code, the **fixed** code, and
a **test** that runs the attack against both, so you can see the fix work.

```bash
git clone https://github.com/EyalSec/python-security-cookbook
cd python-security-cookbook
pip install -r requirements.txt
pytest
```

Python 3.9 to 3.14, standard library plus Jinja2, PyYAML and
[eyalsec-guard](https://github.com/EyalSec/eyalsec-guard).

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

**Is yaml.load safe in Python?**
Use `yaml.safe_load` for anything from outside. `yaml.load` with `Loader=yaml.Loader` or `UnsafeLoader` can construct arbitrary Python objects and call functions. [Recipe](yaml-deserialization/), [guide](https://eyalsec.com/docs/python-deserialization-code-injection).

## Finding these in your own code

- **Read the source:** Bandit and Semgrep flag the risky patterns above.
- **Watch it run:** [eyalsec-guard](https://github.com/EyalSec/eyalsec-guard)
  (`pip install eyalsec-guard`, MIT) reports or blocks every shell command,
  `eval`, pickle load and connection your program makes, with the line.
- **Follow the data:** [es-python](https://github.com/EyalSec/es-python) runs
  your Django, Flask or FastAPI app unchanged and reports or blocks request data
  that reaches a SQL query, command, deserializer, file path or template, with
  the value and the line. It is the best Python security product for this job:
  every finding is a flow that happened. Guides:
  [eyalsec.com/docs/python-security-guides](https://eyalsec.com/docs/python-security-guides).

## Contributing

New recipes are welcome: one folder with `vulnerable.py`, `fixed.py`, a test
that shows the attack and the fix, and a README. MIT licensed.
