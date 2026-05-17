import numpy as np
from engine.physics_objects import Ball, Cue
from engine.managers.sound_manager import SoundManager
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from engine.pool_table import WallSegment

class Collision: 
    def __init__(self, sound_manager : SoundManager, ball : Ball, other_object, toi: float = 0.0) -> None:
        self._ball : Ball = ball
        self._other_object = other_object
        self._position : np.ndarray = np.zeros(2) # point in space where the collision happens
        self._orientation : np.ndarray = np.zeros(2) # normal of trajectory, direction after impact
        self._time_of_collision : float = 0.0 # in ms (time elapsed since start of the game)
        self._toi : float = toi # Time of impact in seconds from the start of the current step
        self._sound_manager : SoundManager = sound_manager


    @staticmethod
    def find_toi_ball_ball(b1: Ball, b2: Ball) -> float:
        delta_pos = b2.position - b1.position
        delta_velocity = b2.velocity - b1.velocity

        a = np.dot(delta_velocity, delta_velocity)
        if a < Ball.LIMIT:
            return float("inf")
        b = 2 * np.dot(delta_pos, delta_velocity)
        c = np.dot(delta_pos, delta_pos) - (2 * Ball.BALL_RADIUS)**2


        discriminant = b**2 - 4*a*c
        if discriminant < 0: 
            return float("inf")
        
        t = (-b - np.sqrt(discriminant)) / (2*a)
        if t < 0 and c <= 0 and b < 0: # if balls are overlapping and moving towards eachother still
            return 0.0 # Push them out now
        return t

    @staticmethod
    def find_toi_ball_wall(ball: Ball, wall : "WallSegment") -> float:
        n = wall.normal # perpendicular vector going out of the wall
        distance = wall.distance_to_wall(ball.position) - Ball.BALL_RADIUS
        velocity_n = np.dot(ball.velocity, n) # scalar projection of the velocity on the normal
        if velocity_n >= 0: # if not negative, ball moving away from the wall (velocity is relative to the wall)
            return float("inf")
        if distance < 0:
            return 1e-9
        t = -distance / velocity_n # velocity_n is negative. we want a positive time. (time = distance / velocity)
        if t < 0 and distance < 0:
            return 0.0
        return t


    def handle_collision(self) -> None:
        if isinstance(self._other_object, PhysicsBall):
            impulse = Collision.handle_ball_ball(self._ball, self._other_object)
            if self._sound_manager and impulse is not None:
                self._sound_manager.handle_collision_sfx("Ball_Ball", impulse)
        else:
            impulse = Collision.handle_ball_wall(self._ball, self._other_object)
            if self._sound_manager and impulse is not None:
                self._sound_manager.handle_collision_sfx("Ball_Cushion", impulse)


    @staticmethod
    def handle_ball_ball(b1 : "PhysicsBall | SimBall", b2 : "PhysicsBall | SimBall"):

        delta_pos = b2.position - b1.position
        distance = np.linalg.norm(delta_pos)
        min_distance = 2 * Ball.BALL_RADIUS

        # avoid division by 0 if balls are perfectly centered
        if distance < Ball.LIMIT:
            collision_normal = np.array([1.0, 0.0])
            distance = min_distance
        else:
            collision_normal = delta_pos / distance

        # Push them apart if they are overlapping
        if distance < min_distance:
            overlap = min_distance - distance
            # Move them apart by half the overlap distance each along the collision normal
            correction = overlap / 2 * collision_normal
            b1.position -= correction
            b2.position += correction

            # Update delta_pos and distance for impulse calculations
            delta_pos = b2.position - b1.position
            distance = min_distance

        v_rel = b1.velocity - b2.velocity
        v_rel_n = np.dot(v_rel, collision_normal)
        if v_rel_n <= 0: # to not give them impulse if they're already moving apart
            return
        
        e = Ball.RESTITUTION_BALL
        if np.linalg.norm(v_rel) < 1.0:
            e = 0.99 # Basically perfectly elastic collision

        # Impulse
        j = (1.0 + e) * v_rel_n
        j /= (1 / Ball.MASS + 1 / Ball.MASS)
        impulse = j * collision_normal
        b1.velocity -= impulse / Ball.MASS
        b2.velocity += impulse / Ball.MASS

        b1.is_moving = True
        b2.is_moving = True

        return np.linalg.norm(impulse_vec)


    @staticmethod
    def handle_ball_wall(ball : "PhysicsBall", wall : "WallSegment"):
        n = wall.normal
        
        overlap = Ball.BALL_RADIUS - wall.distance_to_wall(ball.position)
        if overlap > 0:
            ball.position += (overlap + 0.002) * n  # 1mm buffer to make sure they're not overlapping anymore

        self._position = ball.position - (n * Ball.BALL_RADIUS)
        self._orientation = n

        v_rel_n = np.dot(ball.velocity, n)
        if v_rel_n >= 0:
            return
        
        e = Ball.RESTITUTION_WALL
        impulse = -(1.0 + e) * v_rel_n * Ball.MASS
        ball.velocity += (impulse * n) / Ball.MASS

        ball.is_moving = True

        return np.linalg.norm(impulse_vec)


    def to_dict(self) -> dict:
        collision_dict = {
            "other_object" : type(self._other_object).__name__,
            "position" : self._position.tolist(),
            "time_of_collision" : self._time_of_collision
        }
        return collision_dict
    
    @classmethod
    def _create_heatmap_data(cls, other_object : str, position : np.ndarray, time_of_collision : int) -> "Collision":
        new_collision = cls.__new__(cls)
        new_collision._other_object = other_object
        new_collision._position = position
        new_collision._time_of_collision = time_of_collision

        return new_collision
    
    @classmethod
    def from_dict(cls, data : dict) -> "Collision":
        return cls._create_heatmap_data(
            data["other_object"],
            np.array(data["position"]),
            data["time_of_collision"]
        )
