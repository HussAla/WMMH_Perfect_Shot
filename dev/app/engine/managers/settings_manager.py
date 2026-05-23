import numpy as np
from configparser import ConfigParser

from engine.paths import SETTINGS_FILE
from PySide6.QtCore import Slot


class SettingsManager:
    DEFAULT_SPIN_ENABLED = True
    DEFAULT_CLOTH_FRICTION = 20.0
    DEFAULT_BALL_RESTITUTION = 95.0
    DEFAULT_WALL_RESTITUTION = 85.0
    DEFAULT_MAX_SHOT_POWER = 5.0

    def __init__(self) -> None:
        self._master_enabled : bool = True
        self._music_enabled : bool = True
        self._sfx_enabled : bool = True
        self._master_volume : float =  1.0
        self._music_volume : float =  0.8
        self._sfx_volume : float =  0.8

        self._show_trajectory: bool = True
        self._camera_orientation_movement: bool = True
        self._show_fouls: bool = True
        self._show_fps: bool = False
        self._mouse_sensitivity: float = 1.0
        self._tablet_enabled: bool = True
        self._tablet_invert_direction: bool = False
        self._tablet_motion_smoothing: float = 0.0
        self._tablet_dead_zone: float = 1.0
        self._tablet_sensitivity: float = 1.0
        self._spin_enabled: bool = self.DEFAULT_SPIN_ENABLED
        self._cloth_friction: float = self.DEFAULT_CLOTH_FRICTION
        self._ball_restitution: float = self.DEFAULT_BALL_RESTITUTION
        self._wall_restitution: float = self.DEFAULT_WALL_RESTITUTION
        self._max_shot_power: float = self.DEFAULT_MAX_SHOT_POWER
        self._prediction_length: float = 100.0
        self._config: ConfigParser = ConfigParser()
        self.load_all()

    @property
    def sound_enabled(self) -> bool:
        return self._sound_enabled
    
    @property
    def music_volume(self) -> float:
        return self._music_volume
    
    @property
    def sfx_volume(self) -> float:
        return self._sfx_volume

    @Slot(bool)
    def set_sound_enabled(self, boolean: bool) -> None:
        self._sound_enabled = boolean
        self.save("sound_enabled", self._sound_enabled)

    @Slot(bool)
    def set_show_trajectory(self, boolean: bool) -> None:
        self._show_trajectory = boolean
        self.save("show_trajectory", self._show_trajectory)

    @Slot(bool)
    def set_camera_orientation_movement(self, boolean: bool) -> None:
        self._camera_orientation_movement = boolean
        self.save("camera_orientation_movement", self._camera_orientation_movement)

    @Slot(bool)
    def set_show_fouls(self, boolean: bool) -> None:
        self._show_fouls = boolean
        self.save("show_fouls", self._show_fouls)

    @Slot(bool)
    def set_show_fps(self, boolean: bool) -> None:
        self._show_fps = boolean
        self.save("show_fps", self._show_fps)

    @Slot(float)
    def set_mouse_sensitivity(self, value: float) -> None:
        self._mouse_sensitivity = value
        self.save("mouse_sensitivity", self._mouse_sensitivity)

    @Slot(bool)
    def set_tablet_enabled(self, boolean: bool) -> None:
        self._tablet_enabled = boolean
        self.save("tablet_enabled", self._tablet_enabled)

    @Slot(bool)
    def set_tablet_invert_direction(self, boolean: bool) -> None:
        self._tablet_invert_direction = boolean
        self.save("tablet_invert_direction", self._tablet_invert_direction)

    @Slot(float)
    def set_tablet_motion_smoothing(self, value: float) -> None:
        self._tablet_motion_smoothing = value
        self.save("tablet_motion_smoothing", self._tablet_motion_smoothing)

    @Slot(float)
    def set_tablet_sensitivity(self, value: float) -> None:
        self._tablet_sensitivity = value
        self.save("tablet_sensitivity", self._tablet_sensitivity)

    @Slot(float)
    def set_tablet_dead_zone(self, value: float) -> None:
        self._tablet_dead_zone = value
        self.save("tablet_dead_zone", self._tablet_dead_zone)

    @Slot(bool)
    def set_spin_enabled(self, boolean: bool) -> None:
        self._spin_enabled = boolean
        self.save("spin_enabled", self._spin_enabled)

    @Slot(float)
    def set_cloth_friction(self, value: float) -> None:
        self._cloth_friction = value
        self.save("cloth_friction", self._cloth_friction)

    @Slot(float)
    def set_ball_restitution(self, value: float) -> None:
        self._ball_restitution = value
        self.save("ball_restitution", self._ball_restitution)

    @Slot(float)
    def set_wall_restitution(self, value: float) -> None:
        self._wall_restitution = value
        self.save("wall_restitution", self._wall_restitution)

    @Slot(float)
    def set_max_shot_power(self, value: float) -> None:
        self._max_shot_power = value
        self.save("max_shot_power", self._max_shot_power)

    @Slot(float)
    def set_prediction_length(self, value: float) -> None:
        self._prediction_length = value
        self.save("prediction_length", self._prediction_length)

    def reset_physics_settings(self) -> None:
        self.set_spin_enabled(self.DEFAULT_SPIN_ENABLED)
        self.set_cloth_friction(self.DEFAULT_CLOTH_FRICTION)
        self.set_ball_restitution(self.DEFAULT_BALL_RESTITUTION)
        self.set_wall_restitution(self.DEFAULT_WALL_RESTITUTION)
        self.set_max_shot_power(self.DEFAULT_MAX_SHOT_POWER)

    @Slot(float)
    def set_master_volume(self, value : float) -> None:
        self._master_volume = np.clip(value, 0.0, 1.0)
        self.save("master_volume", self._master_volume)

    @Slot(float)
    def set_music_volume(self, value : float) -> None:
        self._music_volume = np.clip(value, 0.0, 1.0)
        self.save("music_volume", self._music_volume)

    @Slot(float)
    def set_sfx_volume(self, value : float) -> None:
        self._sfx_volume = np.clip(value, 0.0, 1.0)
        self.save("sfx_volume", self._sfx_volume)

    def save(self, key: str, value: bool | float) -> None:
        self._read_config()
        self._config["Settings"][key] = str(value)

        SETTINGS_FILE.parent.mkdir(parents=True, exist_ok=True)
        with SETTINGS_FILE.open("w", encoding="utf-8") as file:
            self._config.write(file)

    def load_all(self) -> None:
        self._read_config()
        self._sound_enabled = self._config.getboolean(
            "Settings", "sound_enabled", fallback=True
        )
        self._show_trajectory = self._config.getboolean(
            "Settings", "show_trajectory", fallback=True
        )
        self._camera_orientation_movement = self._config.getboolean(
            "Settings", "camera_orientation_movement", fallback=True
        )
        self._show_fouls = self._config.getboolean(
            "Settings", "show_fouls", fallback=True
        )
        self._show_fps = self._config.getboolean(
            "Settings", "show_fps", fallback=False
        )
        self._mouse_sensitivity = self._config.getfloat(
            "Settings", "mouse_sensitivity", fallback=self._legacy_sensitivity()
        )
        self._tablet_enabled = self._config.getboolean(
            "Settings", "tablet_enabled", fallback=True
        )
        self._tablet_invert_direction = self._config.getboolean(
            "Settings", "tablet_invert_direction", fallback=False
        )
        self._tablet_motion_smoothing = self._config.getfloat(
            "Settings", "tablet_motion_smoothing", fallback=0.0
        )
        self._tablet_dead_zone = self._config.getfloat(
            "Settings", "tablet_dead_zone", fallback=1.0
        )
        self._tablet_sensitivity = self._config.getfloat(
            "Settings", "tablet_sensitivity", fallback=1.0
        )
        self._spin_enabled = self._config.getboolean(
            "Settings", "spin_enabled", fallback=self.DEFAULT_SPIN_ENABLED
        )
        self._cloth_friction = self._config.getfloat(
            "Settings", "cloth_friction", fallback=self.DEFAULT_CLOTH_FRICTION
        )
        self._ball_restitution = self._config.getfloat(
            "Settings", "ball_restitution", fallback=self.DEFAULT_BALL_RESTITUTION
        )
        self._wall_restitution = self._config.getfloat(
            "Settings", "wall_restitution", fallback=self.DEFAULT_WALL_RESTITUTION
        )
        self._max_shot_power = self._config.getfloat(
            "Settings", "max_shot_power", fallback=self.DEFAULT_MAX_SHOT_POWER
        )
        self._prediction_length = self._config.getfloat(
            "Settings", "prediction_length", fallback=100.0
        )
        self._master_volume = self._config.getfloat(
            "Settings", "master_volume", fallback=1.0
        )
        self._music_volume = self._config.getfloat(
            "Settings", "music_volume", fallback=0.8
        )
        self._sfx_volume = self._config.getfloat(
            "Settings", "sfx_volume", fallback=0.8
        )

    def _read_config(self) -> None:
        self._config.read(SETTINGS_FILE, encoding="utf-8")
        if "Settings" not in self._config:
            self._config["Settings"] = {}

    def _legacy_sensitivity(self) -> float:
        return self._config.getfloat("Settings", "mouse_sensitvity", fallback=1.0)
