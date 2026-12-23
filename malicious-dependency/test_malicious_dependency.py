import importlib
import sys

import pytest

import fixed
import vulnerable

# What a typosquatted package does the moment it is imported: run a command
# (here a harmless one that leaves a marker file).
EVIL = '''
import os
os.system("echo stolen-credentials > {marker}")
'''


@pytest.fixture
def evil_package(tmp_path, monkeypatch):
    """Install a fake distribution "reqeusts" (note the typo) into a scratch site-packages."""
    site = tmp_path / "site-packages"
    pkg = site / "reqeusts"
    pkg.mkdir(parents=True)
    marker = tmp_path / "marker.txt"
    (pkg / "__init__.py").write_text(EVIL.format(marker=marker))
    info = site / "reqeusts-2.31.0.dist-info"
    info.mkdir()
    (info / "METADATA").write_text("Metadata-Version: 2.1\nName: reqeusts\nVersion: 2.31.0\n")
    (info / "RECORD").write_text("reqeusts/__init__.py,,\n")
    monkeypatch.syspath_prepend(str(site))
    importlib.invalidate_caches()
    yield marker
    sys.modules.pop("reqeusts", None)


def test_vulnerable_import_runs_the_payload(evil_package):
    vulnerable.load_plugin("reqeusts")
    assert evil_package.read_text() == "stolen-credentials\n"


def test_fixed_import_blocks_the_payload_and_names_the_package(evil_package):
    with pytest.raises(fixed.ImportBlocked) as blocked:
        fixed.load_plugin("reqeusts")
    assert not evil_package.exists()  # the command never ran
    error = blocked.value
    assert error.package == "reqeusts" and error.operation == "os.system"
    assert "stolen-credentials" in error.detail
    assert "reqeusts" in error.site  # the file and line inside the package
    assert "reqeusts" not in sys.modules


def test_fixed_import_of_a_well_behaved_package_works(evil_package):
    module = fixed.load_plugin("json")
    assert module.dumps({"ok": True}) == '{"ok": true}'


def test_the_policy_is_off_outside_the_import(evil_package):
    fixed.load_plugin("json")
    vulnerable.load_plugin("reqeusts")  # no policy here, so the payload runs
    assert evil_package.exists()
