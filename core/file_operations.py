import os
import shutil
from pathlib import Path
import uuid
import ctypes
from send2trash import send2trash


class FileOperations:

    def _validate_name(self, name):

        if not isinstance(name, str) or not name.strip():
            raise ValueError("Name cannot be empty.")

        if name in (".", ".."):
            raise ValueError("Invalid name.")

        if "\0" in name:
            raise ValueError("Name contains an invalid character.")

        # Windows validation
        if os.name == "nt":

            if any(char in name for char in '<>:"/\\|?*'):
                raise ValueError("Name contains invalid characters.")

            if name.endswith((" ", ".")):
                raise ValueError("Name cannot end with a space or dot.")

            reserved_names = {
                "CON", "PRN", "AUX", "NUL",
                *(f"COM{i}" for i in range(1, 10)),
                *(f"LPT{i}" for i in range(1, 10))
            }

            if name.rstrip(" .").split(".")[0].upper() in reserved_names:
                raise ValueError("This name is reserved by Windows.")

        # Linux validation
        else:

            if "/" in name:
                raise ValueError("Name cannot contain '/'.")

    def _validate_directory_operation(self, source, destination):

        if not source.is_dir() or source.is_symlink():
            return

        source = source.resolve()
        destination = destination.resolve()

        if destination.is_relative_to(source):
            raise ValueError(
                "Cannot copy or move a folder inside itself."
            )


    def copy_item(self, source, destination):

        source = Path(source)
        destination = Path(destination)

        if not source.exists() and not source.is_symlink():
            raise FileNotFoundError(source)

        if not destination.parent.is_dir():
            raise NotADirectoryError(destination.parent)

        self._validate_directory_operation(source, destination)

        if destination.exists() or destination.is_symlink():
            raise FileExistsError(destination)

        temporary_path = self._get_temporary_path(destination)

        try:
            if source.is_dir() and not source.is_symlink():
                shutil.copytree(source, temporary_path, symlinks=True)

            elif source.is_symlink():
                shutil.copy2(
                    source,
                    temporary_path,
                    follow_symlinks=False
                )

            else:
                shutil.copy2(source, temporary_path)

            self._rename_without_overwrite(
                temporary_path,
                destination
            )

        except Exception:
            try:
                if temporary_path.exists() or temporary_path.is_symlink():
                    self.delete_item(temporary_path)
            except OSError:
                pass

            raise


    def _rename_without_overwrite(self, source, destination):

        source = Path(source)
        destination = Path(destination)

        if os.name == "nt":
            os.rename(source, destination)

        elif os.name == "posix" and os.uname().sysname == "Linux":

            try:
                libc = ctypes.CDLL(None, use_errno=True)
            except OSError as error:
                raise NotImplementedError(
                    "Unable to load the C library required for renameat2."
                ) from error

            try:
                renameat2 = libc.renameat2
            except AttributeError:
                raise NotImplementedError(
                    "renameat2 is not available on this system."
                )
            renameat2.argtypes = [
                ctypes.c_int,
                ctypes.c_char_p,
                ctypes.c_int,
                ctypes.c_char_p,
                ctypes.c_uint
            ]
            renameat2.restype = ctypes.c_int

            result = renameat2(
                -100,
                os.fsencode(source),
                -100,
                os.fsencode(destination),
                1
            )

            if result != 0:
                error_code = ctypes.get_errno()
                raise OSError(
                    error_code,
                    os.strerror(error_code),
                    str(destination)
                )

        else:
            raise NotImplementedError(
                "Atomic no-overwrite rename is not supported on this OS."
            )


    def _get_temporary_path(self, destination):

        destination = Path(destination)

        temporary_name = (
            f".{destination.name}.{uuid.uuid4().hex}.tmp"
        )

        return destination.with_name(temporary_name)

    def move_item(self, source, destination):

        source = Path(source)
        destination = Path(destination)

        if not source.exists() and not source.is_symlink():
            raise FileNotFoundError(source)

        self._validate_directory_operation(source, destination)

        if not destination.parent.is_dir():
            raise NotADirectoryError(destination.parent)

        if destination.exists() or destination.is_symlink():
            raise FileExistsError(destination)

        temporary_path = self._get_temporary_path(destination)

        try:
            self.copy_item(source, temporary_path)

            self._rename_without_overwrite(temporary_path, destination)

            self.delete_item(source)

        except Exception:
            try:
                if temporary_path.exists() or temporary_path.is_symlink():
                    self.delete_item(temporary_path)
            except OSError:
                pass

            raise

    def rename_item(self, item_path, new_name):

        item_path = Path(item_path)
        self._validate_name(new_name)

        if not item_path.exists() and not item_path.is_symlink():
            raise FileNotFoundError(item_path)

        new_path = item_path.with_name(new_name)

        if new_path.exists() or new_path.is_symlink():
            raise FileExistsError(new_path)

        item_path.rename(new_path)

        return new_path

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

    def move_to_trash(self, item_path):

        item_path = Path(item_path)

        if not item_path.exists() and not item_path.is_symlink():
            raise FileNotFoundError(item_path)

        send2trash(str(item_path))

    def create_folder(self, parent_directory, folder_name):

        parent_directory = Path(parent_directory)
        self._validate_name(folder_name)

        if not parent_directory.is_dir():
            raise NotADirectoryError(parent_directory)

        folder_path = parent_directory / folder_name

        if folder_path.exists() or folder_path.is_symlink():
            raise FileExistsError(folder_path)

        folder_path.mkdir()

        return folder_path

    def create_file(self, parent_directory, file_name):

        parent_directory = Path(parent_directory)
        self._validate_name(file_name)

        if not parent_directory.is_dir():
            raise NotADirectoryError(parent_directory)

        file_path = parent_directory / file_name

        if file_path.exists() or file_path.is_symlink():
            raise FileExistsError(file_path)

        file_path.touch()

        return file_path