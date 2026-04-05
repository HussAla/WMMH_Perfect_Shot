# this class handles the user's input including the ipad's controls.

from enum import Enum, auto
from PySide6.QtCore import QObject, Signal
from PySide6.QtWidgets import QWidget

from widgets.components.game.pool_table import QPoolTable

class Device(Enum):
    IPAD = auto();
    KEYMOUSE = auto();

class QController(QObject):
    onDeviceChanged: Signal = Signal()

    def __init__(self, parent: QWidget, pool_table: QPoolTable):
        super().__init__(parent)
        from __feature__ import snake_case, true_property # pyright: ignore

        
        self.__pool_table = pool_table
 
    # TODO: implement ipad support
    def connect_ipad(self):
        pass

    
         
