from PySide6.QtMultimedia import QSoundEffect
from PySide6.QtCore import QUrl, QObject, Signal, Slot
from engine.managers.settings_manager import SettingsManager

class SoundManager(QObject):
    def __init__(self, settings_manager : SettingsManager):
        self._sfx : dict = {}
        self._settings_manager : SettingsManager = settings_manager
        # VOIR GEMINI - Besoin du json tjs?        