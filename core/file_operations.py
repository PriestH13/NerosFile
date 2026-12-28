import shutil
from pathlib import Path


class FileOperations:

    def copy_item(self, source, destination):

        source = Path(source)
        destination = Path(destination)

        if not source.exists() and not source.is_symlink():
            raise FileNotFoundError(source)

        if destination.exists() or destination.is_symlink():
            raise FileExistsError(destination)

        if source.is_dir() and not source.is_symlink():
            shutil.copytree(source, destination, symlinks=True)

        elif source.is_symlink():
            shutil.copy2(
                source,
                destination,
                follow_symlinks=False
            )

        else:
            shutil.copy2(source, destination)

    def move_item(self, source, destination):

        source = Path(source)
        destination = Path(destination)

        if not source.exists() and not source.is_symlink():
            raise FileNotFoundError(source)

        if destination.exists() or destination.is_symlink():
            raise FileExistsError(destination)

        shutil.move(str(source), str(destination))

    def delete_item(self, item_path):

        item_path = Path(item_path)

        if not item_path.exists() and not item_path.is_symlink():
            raise FileNotFoundError(item_path)

        if item_path.is_symlink():
            item_path.unlink()

        elif item_path.is_dir():
            shutil.rmtree(item_path)

        else:
            item_path.unlink()

    def create_folder(self, parent_directory, folder_name):

        parent_directory = Path(parent_directory)

        if not parent_directory.is_dir():
            raise NotADirectoryError(parent_directory)

        folder_path = parent_directory / folder_name

        if folder_path.exists() or folder_path.is_symlink():
            raise FileExistsError(folder_path)

        folder_path.mkdir()

        return folder_path

    def create_file(self, parent_directory, file_name):

        parent_directory = Path(parent_directory)

        if not parent_directory.is_dir():
            raise NotADirectoryError(parent_directory)

        file_path = parent_directory / file_name

        if file_path.exists() or file_path.is_symlink():
            raise FileExistsError(file_path)

        file_path.touch()

        return file_path