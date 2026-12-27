import shutil
from pathlib import Path

class FileManager:

    def copy_item(self, source, destination):
        source = Path(source)
        destination = Path(destination)

        if not source.exists():
            raise FileNotFoundError(source)

        if destination.exists():
            raise FileExistsError(destination)

        if source.is_dir() and not source.is_symlink():
            shutil.copytree(source, destination)
        else:
            shutil.copy2(source, destination)

    def move_item(self, source, destination):
        source = Path(source)
        destination = Path(destination)

        if not source.exists():
            raise FileNotFoundError(source)

        if destination.exists():
            raise FileExistsError(destination)

        shutil.move(str(source), str(destination))

    def delete_item(self, item_path):
        item_path = Path(item_path)

        if not item_path.exists() and not item_path.is_symlink():
            raise FileNotFoundError(item_path)

        if item_path.is_dir() and not item_path.is_symlink():
            shutil.rmtree(item_path)
        else:
            item_path.unlink()

    def sort_items(self, entries, sort_by="name", reverse=False):

        # Separate directories from files
        directories = []
        files = []

        for entry in entries:
            if entry.is_dir():
                directories.append(entry)
            else:
                files.append(entry)

        # Sort each group independently
        directories = sorted(
            directories,
            key=lambda entry: self._get_sort_key(entry, sort_by),
            reverse=reverse
        )

        files = sorted(
            files,
            key=lambda entry: self._get_sort_key(entry, sort_by),
            reverse=reverse
        )

        return directories + files

    def _get_sort_key(self, entry, sort_by):

        try:
            if sort_by == "name":
                return entry.name.lower()

            elif sort_by == "size":
                return entry.stat().st_size

            elif sort_by == "date":
                return entry.stat().st_mtime

            elif sort_by == "type":
                return entry.suffix.lower()

            else:
                raise ValueError(f"Unsupported sorting option: {sort_by}")

        except OSError:
            return 0 if sort_by in ("size", "date") else ""
