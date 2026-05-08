# this is a server that handles the ipad controls
import asyncio

import websocket
from engine.managers.settings_manager import SettingsManager
from PySide6.QtCore import QObject, Signal


class NetworkConnection(QObject):
    onGyroChanged: Signal = Signal(float)

    def __init__(self, parent: QObject, settings_manager: SettingsManager) -> None:
        super().__init__(parent)

        self.__settings_manager = settings_manager
        self.__angle = 0

    def on_ipad_connected(self):
        pass
