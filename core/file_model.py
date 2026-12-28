from pathlib import Path


class FileModel:

    def get_directory_contents(self, directory):

        directory = Path(directory)

        if not directory.is_dir():
            raise NotADirectoryError(directory)

        return list(directory.iterdir())

    def sort_items(self, entries, sort_by="name", reverse=False):

        directories = []
        files = []

        for entry in entries:
            if entry.is_dir():
                directories.append(entry)
            else:
                files.append(entry)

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
                raise ValueError(
                    f"Unsupported sorting option: {sort_by}"
                )

        except OSError:
            return 0 if sort_by in ("size", "date") else ""