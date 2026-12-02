import shutil
import tarfile
from datetime import datetime
from pathlib import Path

from onedep_manager.shell.plugin_loader import FilePlugin


def _timestamp() -> str:
    return datetime.now().strftime("%Y%m%d_%H%M%S")


class BackupPlugin(FilePlugin):
    """`files backup` -- back up the current selection into a dated folder
    (default) or a `--compress`ed .tar.gz, both named
    `<entry_id>_<date>_<time>`, under --dest (default: cwd)."""

    name = "backup"
    help = "Back up the selection to a dated folder, or --compress into a tar.gz"

    def run(self, files, context=None, dest=None, compress=False, **kwargs) -> None:
        if not files:
            print("No files selected. Use `files find ... -s` first.")
            return

        entry_id = context.current_entry if context else None
        if not entry_id:
            print("files backup: no entry selected. Set one with 'entry <id>' first.")
            return

        base_dir = Path(dest) if dest else Path.cwd()
        base_dir.mkdir(parents=True, exist_ok=True)
        name = f"{entry_id}_{_timestamp()}"

        if compress:
            archive = base_dir / f"{name}.tar.gz"
            with tarfile.open(archive, "w:gz") as tar:
                for f in files:
                    tar.add(f, arcname=f.name)
            print(f"backed up {len(files)} file(s) to {archive}")
        else:
            target = base_dir / name
            target.mkdir(parents=True, exist_ok=True)
            for f in files:
                shutil.copy(f, target)
            print(f"backed up {len(files)} file(s) to {target}")
