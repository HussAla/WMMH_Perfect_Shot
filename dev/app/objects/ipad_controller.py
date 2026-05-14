from engine.managers.settings_manager import SettingsManager
from network.server import QBridge
from PySide6.QtCore import QObject, Slot
from PySide6.QtGui import QVector3D
from widgets.objects.cue import QCue


class QIPadController(QObject):
    # connects the cue with the ipad

    def __init__(
        self,
        parent: QObject,
        cue: QCue,
        bridge: QBridge,
        settings_manager: SettingsManager,
    ):
        super().__init__(parent)

        # setting the slots

        self.__cue = cue
        self.__settings_manager = settings_manager

        # connecting slots

        bridge.onAngleChanged.connect(self.on_angle_changed)
        bridge.onPowerChanged.connect(self.on_power_changed)
        bridge.onShoot.connect(self.on_shoot)

    @Slot(float)
    def on_angle_changed(self, angle: float):
        print("angle changed")
        if not self.__settings_manager._tablet_enabled:
            # ignore if the tablet is not enabled in settings
            return
        # tell the cue to change angle

        self.__cue.rotation = QVector3D(0, angle, self.__cue.TILT)
        self.__cue.update_position()

    @Slot(float)
    def on_shoot(self, power: float):
        if not self.__settings_manager._tablet_enabled:
            # ignore if the tablet is not enabled in settings
            return

        self.__cue.onCueShoot.emit(power)

    @Slot(float)
    def on_power_changed(self, power: float):
        if not self.__settings_manager._tablet_enabled:
            # ignore if the tablet is not enabled in settings
            return

        self.__cue.power_widget.power = power
