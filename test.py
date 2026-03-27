# written by chat gpt
# i wanted to visually know the difference between each size policies, so i asked chat gpt.

from PySide6 import QtCore, QtGui, QtWidgets


policy_names = [
    "Fixed",
    "Minimum",
    "Maximum",
    "Preferred",
    "Expanding",
    "MinimumExpanding",
    "Ignored",
]

policy_values = {
    name: getattr(QtWidgets.QSizePolicy.Policy, name)
    for name in policy_names
}

policy_labels = {
    "Fixed": "reste presque fixe",
    "Minimum": "peut grandir, évite de rétrécir",
    "Maximum": "peut rétrécir, évite de grandir",
    "Preferred": "préfère sa taille idéale",
    "Expanding": "veut l'espace libre",
    "MinimumExpanding": "minimum + veut l'espace libre",
    "Ignored": "ignore presque son sizeHint",
}


class TestWidget(QtWidgets.QWidget):
    def __init__(self, policy_name="Preferred", parent=None):
        super().__init__(parent)

        self._preferred_size = QtCore.QSize(150, 60)

        self.setSizePolicy(
            policy_values[policy_name],
            QtWidgets.QSizePolicy.Policy.Fixed,
        )
        self.setMinimumHeight(60)
        self.setContextMenuPolicy(QtCore.Qt.ContextMenuPolicy.DefaultContextMenu)

    def sizeHint(self):
        return self._preferred_size

    def minimumSizeHint(self):
        return QtCore.QSize(30, 40)

    def set_horizontal_policy(self, policy):
        sp = self.sizePolicy()
        sp.setHorizontalPolicy(policy)
        self.setSizePolicy(sp)
        self.updateGeometry()
        self.update()

    def contextMenuEvent(self, event):
        menu = QtWidgets.QMenu(self)
        group = QtGui.QActionGroup(menu)
        group.setExclusive(True)

        current = self.sizePolicy().horizontalPolicy()

        for name in policy_names:
            action = menu.addAction(name)
            action.setCheckable(True)
            action.setData(policy_values[name])
            action.setChecked(policy_values[name] == current)
            group.addAction(action)

        chosen = menu.exec(event.globalPos())
        if chosen is not None:
            self.set_horizontal_policy(chosen.data())

    def paintEvent(self, event):
        painter = QtGui.QPainter(self)
        painter.setRenderHint(QtGui.QPainter.RenderHint.Antialiasing)

        rect = self.rect().adjusted(1, 1, -1, -1)

        painter.setPen(QtGui.QPen(QtGui.QColor("#2c3e50"), 2))
        painter.setBrush(QtGui.QColor("#d6eaf8"))
        painter.drawRoundedRect(rect, 10, 10)

        policy_name = self.sizePolicy().horizontalPolicy().name
        text = (
            f"{policy_name}\n"
            f"{policy_labels.get(policy_name, '')}\n"
            f"sizeHint: {self.sizeHint().width()} x {self.sizeHint().height()}\n"
            f"current: {self.width()} x {self.height()}\n"
            f"(clic droit pour changer)"
        )

        painter.drawText(
            self.rect().adjusted(8, 8, -8, -8),
            QtCore.Qt.AlignmentFlag.AlignCenter,
            text,
        )


class DemoWindow(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Visualisation des QSizePolicy")
        self.resize(1100, 260)

        main_layout = QtWidgets.QVBoxLayout(self)

        info = QtWidgets.QLabel(
            "Tire les séparateurs pour voir le comportement.\n"
            "Clic droit sur un bloc pour changer sa policy."
        )
        info.setAlignment(QtCore.Qt.AlignmentFlag.AlignCenter)
        main_layout.addWidget(info)

        splitter = QtWidgets.QSplitter(QtCore.Qt.Orientation.Horizontal)
        main_layout.addWidget(splitter)

        for name in ["Fixed", "Preferred", "Expanding"]:
            splitter.addWidget(TestWidget(name))

        splitter.setSizes([220, 220, 220])


if __name__ == "__main__":
    app = QtWidgets.QApplication([])
    window = DemoWindow()
    window.show()
    app.exec()
