import sys

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QApplication,
    QWidget,
    QVBoxLayout,
    QHBoxLayout,
    QLabel,
    QSpinBox,
    QComboBox,
    QCheckBox,
    QGroupBox,
    QGridLayout,
    QSizePolicy,
    QFrame,
)


POLICIES = {
    "Fixed": QSizePolicy.Policy.Fixed,
    "Minimum": QSizePolicy.Policy.Minimum,
    "Maximum": QSizePolicy.Policy.Maximum,
    "Preferred": QSizePolicy.Policy.Preferred,
    "Expanding": QSizePolicy.Policy.Expanding,
    "MinimumExpanding": QSizePolicy.Policy.MinimumExpanding,
    "Ignored": QSizePolicy.Policy.Ignored,
}


class DemoBox(QFrame):
    def __init__(self, title: str, color: str):
        super().__init__()
        self.title = title
        self.color = color

        self.setFrameShape(QFrame.Shape.Box)
        self.setStyleSheet(f"""
            QFrame {{
                background: {color};
                border: 2px solid black;
            }}
            QLabel {{
                background: transparent;
                color: white;
                font-weight: bold;
            }}
        """)

        self.main_layout = QVBoxLayout(self)
        self.main_layout.setContentsMargins(8, 8, 8, 8)

        self.title_label = QLabel(title)
        self.title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.info_label = QLabel()
        self.info_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.info_label.setWordWrap(True)

        self.main_layout.addWidget(self.title_label)
        self.main_layout.addStretch()
        self.main_layout.addWidget(self.info_label)
        self.main_layout.addStretch()

        self.setSizePolicy(QSizePolicy.Policy.Preferred, QSizePolicy.Policy.Expanding)

    def set_info(self, text: str):
        self.info_label.setText(text)


class StretchDemo(QWidget):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Interactive Stretch Factor Demo")
        self.resize(1200, 700)

        self._build_ui()
        self.apply_changes()

    def _build_ui(self):
        root = QVBoxLayout(self)

        explanation = QLabel(
            "Stretch factors share extra horizontal space.\n"
            "A widget with stretch 0 can still grow, but it has no priority for the surplus.\n"
            "Fixed sizes and size policies can limit what stretch can actually do."
        )
        explanation.setAlignment(Qt.AlignmentFlag.AlignCenter)
        explanation.setWordWrap(True)
        root.addWidget(explanation)

        top = QHBoxLayout()
        root.addLayout(top, 1)

        # Controls
        controls = QGroupBox("Controls")
        controls_layout = QGridLayout(controls)
        top.addWidget(controls, 0)

        self.widgets_data = []

        names = ["A", "B", "C"]
        colors = ["#b33939", "#227093", "#218c74"]

        row = 0
        for i, name in enumerate(names):
            title = QLabel(f"Widget {name}")
            title.setStyleSheet("font-weight: bold;")

            stretch_spin = QSpinBox()
            stretch_spin.setRange(0, 10)
            stretch_spin.setValue(i)

            policy_combo = QComboBox()
            for key in POLICIES:
                policy_combo.addItem(key)
            policy_combo.setCurrentText("Expanding")

            fixed_check = QCheckBox("Fixed width")
            fixed_width_spin = QSpinBox()
            fixed_width_spin.setRange(20, 1000)
            fixed_width_spin.setValue(150)

            controls_layout.addWidget(title, row, 0)
            controls_layout.addWidget(QLabel("Stretch"), row, 1)
            controls_layout.addWidget(stretch_spin, row, 2)
            controls_layout.addWidget(QLabel("Policy"), row, 3)
            controls_layout.addWidget(policy_combo, row, 4)
            controls_layout.addWidget(fixed_check, row, 5)
            controls_layout.addWidget(fixed_width_spin, row, 6)

            self.widgets_data.append({
                "name": name,
                "color": colors[i],
                "stretch": stretch_spin,
                "policy": policy_combo,
                "fixed_check": fixed_check,
                "fixed_width": fixed_width_spin,
            })

            stretch_spin.valueChanged.connect(self.apply_changes)
            policy_combo.currentTextChanged.connect(self.apply_changes)
            fixed_check.toggled.connect(self.apply_changes)
            fixed_width_spin.valueChanged.connect(self.apply_changes)

            row += 1

        self.equal_height_check = QCheckBox("Use equal vertical stretch in preview")
        self.equal_height_check.setChecked(True)
        self.equal_height_check.toggled.connect(self.apply_changes)
        controls_layout.addWidget(self.equal_height_check, row, 0, 1, 7)

        self.summary = QLabel()
        self.summary.setWordWrap(True)
        self.summary.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        self.summary.setStyleSheet("""
            QLabel {
                background: #111;
                color: #ddd;
                border: 1px solid #555;
                padding: 8px;
                font-family: monospace;
            }
        """)
        controls_layout.addWidget(self.summary, row + 1, 0, 1, 7)

        # Preview
        preview_group = QGroupBox("Preview")
        preview_outer = QVBoxLayout(preview_group)
        top.addWidget(preview_group, 1)

        self.preview_container = QWidget()
        self.preview_container.setStyleSheet("""
            QWidget {
                background: #2f3640;
                border: 2px solid #555;
            }
        """)
        self.preview_layout = QHBoxLayout(self.preview_container)
        self.preview_layout.setContentsMargins(12, 12, 12, 12)
        self.preview_layout.setSpacing(12)

        preview_outer.addWidget(self.preview_container, 1)

        self.boxes = []
        for item in self.widgets_data:
            box = DemoBox(f"Widget {item['name']}", item["color"])
            self.boxes.append(box)

        for box in self.boxes:
            self.preview_layout.addWidget(box)

    def resizeEvent(self, event):
        super().resizeEvent(event)
        self.refresh_info()

    def apply_changes(self):
        for box, item in zip(self.boxes, self.widgets_data):
            policy = POLICIES[item["policy"].currentText()]
            box.setSizePolicy(policy, QSizePolicy.Policy.Expanding)

            # reset constraints
            box.setMinimumWidth(0)
            box.setMaximumWidth(16777215)

            if item["fixed_check"].isChecked():
                w = item["fixed_width"].value()
                box.setFixedWidth(w)
            else:
                box.setMinimumWidth(60)

        # remove and re-add with new stretch
        while self.preview_layout.count():
            child = self.preview_layout.takeAt(0)
            widget = child.widget()
            if widget is not None:
                widget.setParent(None)

        for box, item in zip(self.boxes, self.widgets_data):
            self.preview_layout.addWidget(box, item["stretch"].value())

        self.refresh_info()

    def refresh_info(self):
        lines = []
        total_stretch = sum(item["stretch"].value() for item in self.widgets_data)

        for box, item in zip(self.boxes, self.widgets_data):
            stretch = item["stretch"].value()
            policy_name = item["policy"].currentText()
            fixed = item["fixed_check"].isChecked()
            fixed_width = item["fixed_width"].value()

            info = [
                f"stretch = {stretch}",
                f"policy = {policy_name}",
                f"width = {box.width()}",
            ]
            if fixed:
                info.append(f"fixed = {fixed_width}")

            box.set_info("\n".join(info))

            lines.append(
                f"{item['name']}: stretch={stretch}, "
                f"policy={policy_name}, width={box.width()}, "
                f"fixed={'yes' if fixed else 'no'}"
            )

        explanation = (
            f"Total stretch = {total_stretch}\n\n"
            + "\n".join(lines)
            + "\n\nNotes:\n"
              "- stretch only distributes extra space\n"
              "- a fixed width can block stretching\n"
              "- Expanding usually cooperates best with stretch\n"
              "- stretch 0 = no special claim on the surplus"
        )
        self.summary.setText(explanation)


if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = StretchDemo()
    window.show()
    sys.exit(app.exec())
