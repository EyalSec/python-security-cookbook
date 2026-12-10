import io
import tarfile
import zipfile

import pytest

import fixed
import vulnerable


@pytest.fixture
def evil_zip(tmp_path):
    path = tmp_path / "upload.zip"
    with zipfile.ZipFile(path, "w") as zf:
        zf.writestr("readme.txt", "hello")
        zf.writestr("../escaped.txt", "written outside the destination")
    return path


@pytest.fixture
def evil_tar(tmp_path):
    path = tmp_path / "upload.tar"
    with tarfile.open(path, "w") as tf:
        data = b"written outside the destination"
        info = tarfile.TarInfo("../escaped.txt")
        info.size = len(data)
        tf.addfile(info, io.BytesIO(data))
    return path


def test_vulnerable_writes_outside_the_destination(evil_zip, tmp_path):
    dest = tmp_path / "unpacked"
    dest.mkdir()
    vulnerable.extract(str(evil_zip), str(dest))
    assert (tmp_path / "escaped.txt").read_text() == "written outside the destination"


def test_fixed_refuses_the_archive(evil_zip, tmp_path):
    dest = tmp_path / "unpacked"
    dest.mkdir()
    with pytest.raises(ValueError, match="escapes"):
        fixed.extract(str(evil_zip), str(dest))
    assert not (tmp_path / "escaped.txt").exists()


def test_fixed_extracts_a_normal_archive(tmp_path):
    good = tmp_path / "good.zip"
    with zipfile.ZipFile(good, "w") as zf:
        zf.writestr("docs/readme.txt", "hello")
    dest = tmp_path / "unpacked"
    dest.mkdir()
    fixed.extract(str(good), str(dest))
    assert (dest / "docs" / "readme.txt").read_text() == "hello"


def test_tar_data_filter_refuses_the_archive(evil_tar, tmp_path):
    dest = tmp_path / "unpacked"
    dest.mkdir()
    with pytest.raises(tarfile.TarError):
        fixed.extract_tar(str(evil_tar), str(dest))
    assert not (tmp_path / "escaped.txt").exists()
