from PySide6.QtCore import QMargins, QPointF, QSize, Qt, Slot
from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget
from widgets.components.absolute_position import QAbsolutePositionWidget


class QFPSWidget(QAbsolutePositionWidget):
    def __init__(self, parent: QWidget):
        from __feature__ import snake_case, true_property  # pyright: ignore

        super().__init__(parent)
        self.anchor_point = QPointF(1, 0)
        self.relative_position = QPointF(0.985, 0.015)
        self.absolute_size = QSize(74, 28)
        self.set_attribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)

        self.__layout = QVBoxLayout(self)
        self.__layout.contents_margins = QMargins(8, 3, 8, 3)  # pyright: ignore
        self.__label = QLabel("0 FPS", self)
        self.__label.alignment = Qt.AlignmentFlag.AlignCenter
        self.__layout.add_widget(self.__label)

        self.style_sheet = """
            QFPSWidget {
                background-color: rgba(0, 0, 0, 135);
                border-radius: 4px;
            }
            QLabel {
                color: white;
                font-size: 12px;
                font-weight: 600;
            }
        """

    @Slot(int)
    def set_fps(self, fps: int) -> None:
        self.__label.text = f"{fps} FPS"

    @Slot(bool)
    def set_enabled(self, enabled: bool) -> None:
        self.visible = enabled
