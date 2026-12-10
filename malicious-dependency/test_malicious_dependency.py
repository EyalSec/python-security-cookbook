import importlib
import sys

import pytest

import eyalsec_guard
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
    eyalsec_guard.uninstall()


def test_vulnerable_import_runs_the_payload(evil_package):
    vulnerable.load_plugin("reqeusts")
    assert evil_package.read_text() == "stolen-credentials\n"


def test_fixed_import_blocks_the_payload_and_names_the_package(evil_package):
    with pytest.raises(eyalsec_guard.GuardBlocked) as blocked:
        fixed.load_plugin("reqeusts")
    assert not evil_package.exists()  # the command never ran
    event = blocked.value.event
    assert event.distribution == "reqeusts" and event.category == "command"
    report = eyalsec_guard.active().dependency_report()
    entry = [d for d in report["dependencies"] if d["name"] == "reqeusts"][0]
    assert entry["version"] == "2.31.0"
    assert any("stolen-credentials" in c for c in entry["commands"])


def test_fixed_import_of_a_well_behaved_package_works(evil_package):
    module, guard = fixed.load_plugin("json")
    assert module.dumps({"ok": True}) == '{"ok": true}'
