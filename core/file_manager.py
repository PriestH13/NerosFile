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
