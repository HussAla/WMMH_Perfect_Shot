# this class is for implementing an image slider

from typing import override
from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QIcon, QPainter, QPixmap
from PySide6.QtWidgets import QSlider, QWidget, QLabel, QHBoxLayout
from widgets.utils.q_real_scroll_spin import QRealScrollSpin


class QImageRealScrollSpin(QRealScrollSpin):
    def __init__(self,parent: QWidget, handle_image_url: str, groove_image_url: str, title: str = ""):
        super().__init__(title, parent)

        from __feature__ import snake_case, true_property # pyright: ignore
        
        self.set_property("class","img_scrollspin")
        # self.auto_fill_background = False
        # self.set_attribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        self._value_scroll_bar.set_property("class", "img_scrollspin")
        self._value_spin_box.set_property("class", "img_scrollspin")
        
        # setting the image

        self.icon = QIcon(image_url)
        self.flat = True
        self.focus_policy = Qt.NoFocus
        self._value_scroll_bar.focus_policy = Qt.NoFocus
        self._value_spin_box.focus_policy = Qt.NoFocus

        self._icon_label = QLabel()
        pixmap = QPixmap(image_url)
        if not pixmap.is_null():
            # Matching your button's logic: fixed size for the starting UI
            self._icon_label.pixmap = pixmap.scaled(
                QSize(200, 50), # Matching your QImageButton's QSize(200, 50)
                Qt.AspectRatioMode.KeepAspectRatio, 
                Qt.TransformationMode.SmoothTransformation
            )

        layout = self.layout()
        if isinstance(layout, QHBoxLayout):
            layout.insert_widget(0, self._icon_label)
            layout.spacing = 0 
