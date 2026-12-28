class SelectionManager:

    def invert_selection(self, widget):

        for index in range(widget.count()):

            item = widget.item(index)
            item.setSelected(not item.isSelected())