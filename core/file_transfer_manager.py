
from pathlib import Path
from core.file_operations import FileOperations
from core.clipboard_manager import ClipboardManager


class FileTransferManager:

    def __init__(self):
        self.file_operations = FileOperations()
        self.clipboard_manager = ClipboardManager()

    def copy(self, paths):
        self.clipboard_manager.copy_paths(paths)

    def cut(self, paths):
        self.clipboard_manager.cut_paths(paths)

    def transfer(self, paths, destination_directory, operation):

        destination_directory = Path(destination_directory)

        errors = []
        remaining_paths = []

        for source in paths:
            source = Path(source)
            destination = destination_directory / source.name

            try:
                if source.resolve() == destination.resolve():
                    continue

                if operation == "cut":
                    self.file_operations.move_item(
                        source,
                        destination
                    )

                elif operation == "copy":
                    self.file_operations.copy_item(
                        source,
                        destination
                    )

                else:
                    raise ValueError("Invalid transfer operation.")

            except (OSError, ValueError, NotImplementedError) as error:
                errors.append(f"{source.name}: {error}")

                if operation == "cut":
                    remaining_paths.append(source)

        return errors, remaining_paths

    def paste(self, destination_directory):

        clipboard_paths = self.clipboard_manager.get_paths()

        if not clipboard_paths:
            return []

        operation = self.clipboard_manager.get_operation()

        errors, remaining_paths = self.transfer(
            clipboard_paths,
            destination_directory,
            operation
        )

        if operation == "cut":
            if remaining_paths:
                self.clipboard_manager.cut_paths(remaining_paths)
            else:
                self.clipboard_manager.clear()

        return errors
