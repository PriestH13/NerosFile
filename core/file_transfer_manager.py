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

    def paste(self, destination_directory):

            clipboard_paths = self.clipboard_manager.get_paths()
            if not clipboard_paths:
                return []

            operation = self.clipboard_manager.get_operation()

            errors=[]
            remaining_paths = []

            destination_directory= Path(destination_directory)

            for source in clipboard_paths:
                source=Path(source)
                destination =destination_directory / source.name

                try:
                    if source.resolve() == destination.resolve():
                        continue

                    if source.is_dir() and not source.is_symlink():
                        if destination.resolve().is_relative_to(source.resolve()):
                            raise ValueError("Cannot place a folder inside itself.")

                    if operation == "cut":
                        self.file_operations.move_item(
                            source,
                            destination
                        )
                    else:
                        self.file_operations.copy_item(
                            source,
                            destination
                        )
                except (OSError,ValueError) as error:
                    errors.append(f"{source.name}: {error}")
                    if operation == "cut":
                        remaining_paths.append(source)
            if operation == "cut":
                if remaining_paths:
                    self.clipboard_manager.cut_paths(remaining_paths)
                else:
                    self.clipboard_manager.clear()
                return errors
      

