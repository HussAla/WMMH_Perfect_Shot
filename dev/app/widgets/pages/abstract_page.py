# enforces the blueprint of a page


from typing import TYPE_CHECKING
from PySide6.QtCore import Slot
from PySide6.QtWidgets import QWidget

if TYPE_CHECKING:
    from main import QPageHandler


class QPage(QWidget):
    return_id: str
    page_id: str

    def __init__(self,parent: 'QPageHandler'):
        super().__init__(parent)

        from __feature__ import snake_case, true_property # pyright: ignore

        self._parent = parent
        self._render_ui()
        self._handle_widgets()


    def _render_ui(self):
        raise NotImplementedError

    def _handle_widgets(self):
        raise NotImplementedError

    @Slot()
    def get_page_from_id(self,id: str) -> "QPage":
        return self._parent.get_page_from_id(id)

    @Slot()
    def go_to_page_from_id(self,id: str):
        self._parent.go_to_page_from_id(id)
    
    @Slot()
    def return_to_page(self):
        self.go_to_page_from_id(self.return_id)
