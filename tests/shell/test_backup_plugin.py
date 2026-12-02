import tarfile

import pytest

from onedep_manager.shell.context import ShellContext
from onedep_manager.shell.plugins import backup as backup_module
from onedep_manager.shell.plugins.backup import BackupPlugin


@pytest.fixture
def plugin():
    return BackupPlugin()


@pytest.fixture(autouse=True)
def fixed_timestamp(monkeypatch):
    monkeypatch.setattr(backup_module, "_timestamp", lambda: "20260917_120000")


def _make_files(src_dir, *names):
    src_dir.mkdir(parents=True, exist_ok=True)
    files = []
    for name in names:
        p = src_dir / name
        p.write_text(name)
        files.append(p)
    return files


def _context(entry_id="D_800000"):
    context = ShellContext()
    if entry_id:
        context.set_entry(entry_id)
    return context


def test_backup_creates_dated_folder_in_cwd_by_default(tmp_path, monkeypatch, plugin):
    monkeypatch.chdir(tmp_path)
    files = _make_files(tmp_path / "src", "D_800000_model_P1.cif.V1")

    plugin.run(files, context=_context())

    target = tmp_path / "D_800000_20260917_120000"
    assert (target / "D_800000_model_P1.cif.V1").read_text() == "D_800000_model_P1.cif.V1"


def test_backup_uses_dest_when_given(tmp_path, plugin):
    files = _make_files(tmp_path / "src", "D_800000_model_P1.cif.V1")
    dest = tmp_path / "out"

    plugin.run(files, context=_context(), dest=str(dest))

    assert (dest / "D_800000_20260917_120000" / "D_800000_model_P1.cif.V1").exists()


def test_backup_creates_missing_dest_directory(tmp_path, plugin):
    files = _make_files(tmp_path / "src", "D_800000_model_P1.cif.V1")
    dest = tmp_path / "does" / "not" / "exist"

    plugin.run(files, context=_context(), dest=str(dest))

    assert (dest / "D_800000_20260917_120000" / "D_800000_model_P1.cif.V1").exists()


def test_backup_copies_all_selected_files(tmp_path, monkeypatch, plugin):
    monkeypatch.chdir(tmp_path)
    files = _make_files(tmp_path / "src", "D_800000_model_P1.cif.V1", "D_800000_sf_P1.cif.V1")

    plugin.run(files, context=_context())

    target = tmp_path / "D_800000_20260917_120000"
    assert (target / "D_800000_model_P1.cif.V1").exists()
    assert (target / "D_800000_sf_P1.cif.V1").exists()


def test_backup_with_compress_creates_tar_gz(tmp_path, monkeypatch, plugin):
    monkeypatch.chdir(tmp_path)
    files = _make_files(tmp_path / "src", "D_800000_model_P1.cif.V1", "D_800000_sf_P1.cif.V1")

    plugin.run(files, context=_context(), compress=True)

    archive = tmp_path / "D_800000_20260917_120000.tar.gz"
    assert archive.exists()
    with tarfile.open(archive) as tar:
        names = tar.getnames()
    assert "D_800000_model_P1.cif.V1" in names
    assert "D_800000_sf_P1.cif.V1" in names


def test_backup_compress_uses_dest(tmp_path, plugin):
    files = _make_files(tmp_path / "src", "D_800000_model_P1.cif.V1")
    dest = tmp_path / "out"

    plugin.run(files, context=_context(), compress=True, dest=str(dest))

    assert (dest / "D_800000_20260917_120000.tar.gz").exists()


def test_backup_without_current_entry_reports_error(tmp_path, monkeypatch, plugin, capsys):
    monkeypatch.chdir(tmp_path)
    files = _make_files(tmp_path / "src", "D_800000_model_P1.cif.V1")

    plugin.run(files, context=_context(entry_id=None))

    assert "no entry selected" in capsys.readouterr().out


def test_backup_with_no_files_selected_reports_message(plugin, capsys):
    plugin.run([], context=_context())

    assert "No files selected" in capsys.readouterr().out


def test_backup_ignores_unused_resolver_kwarg(tmp_path, monkeypatch, plugin):
    # dispatch() always injects `resolver` alongside `context`; backup
    # doesn't need it, so it must land harmlessly in **kwargs.
    monkeypatch.chdir(tmp_path)
    files = _make_files(tmp_path / "src", "D_800000_model_P1.cif.V1")

    plugin.run(files, context=_context(), resolver=object())

    assert (tmp_path / "D_800000_20260917_120000" / "D_800000_model_P1.cif.V1").exists()
