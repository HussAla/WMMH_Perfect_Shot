# this is a server that handles the ipad controls
import asyncio
from PySide6.QtCore import QObject, Signal
import websocket


class NetworkConnection(QObject):

    onGyroChanged: Signal = Signal(float)

    def __init__(self) -> None:
        pass

    def connect_to_ipad(self):
        pass



def main():

    websocket.



if __name__ == "__main__":
    main()
