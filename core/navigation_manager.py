class NavigationManager:

    def __init__(self):
        self.history = []
        self.history_index = -1

    def add_path(self, path):

        self.history = self.history[:self.history_index + 1]

        self.history.append(path)
        self.history_index += 1

    def get_previous_path(self):

        if self.history_index <= 0:
            return None

        return self.history[self.history_index - 1]

    def get_next_path(self):

        if self.history_index >= len(self.history) - 1:
            return None

        return self.history[self.history_index + 1]

    def go_back(self):
        if self.history_index > 0:
            self.history_index -= 1

    def go_forward(self):
        if self.history_index < len(self.history) - 1:
            self.history_index += 1

    def can_go_back(self):
        return self.history_index > 0

    def can_go_forward(self):
        return self.history_index < len(self.history) - 1