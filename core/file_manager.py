from core.file_operations import FileOperations
from core.file_model import FileModel


class FileManager:

    def __init__(self):
        self.operations = FileOperations()
        self.model = FileModel()

    # File operations

    def copy_item(self, source, destination):
        self.operations.copy_item(source, destination)

    def move_item(self, source, destination):
        self.operations.move_item(source, destination)

    def rename_item(self, item_path, new_name):
        return self.operations.rename_item(item_path, new_name)

    def delete_items(self, item_paths):

        errors = []

        for item_path in item_paths:
            try:
                self.operations.delete_item(item_path)

            except OSError as error:
                errors.append(f"{item_path.name}: {error}")

        return errors

    def create_folder(self, parent_directory, folder_name):
        return self.operations.create_folder(
            parent_directory,
            folder_name
        )

    def create_file(self, parent_directory, file_name):
        return self.operations.create_file(
            parent_directory,
            file_name
        )

    # File model

    def get_directory_contents(self, directory):
        return self.model.get_directory_contents(directory)

    def sort_items(self, entries, sort_by="name", reverse=False):
        return self.model.sort_items(
            entries,
            sort_by,
            reverse
        )