from typing import TYPE_CHECKING

import numpy as np
from engine.physics_objects import PhysicsBall, Cue, SimBall
from engine.managers.sound_manager import SoundManager
from engine.physics_objects import Ball, Cue

if TYPE_CHECKING:
    from engine.pool_table import WallSegment

class Collision: 
    def __init__(self, sound_manager : SoundManager, ball : PhysicsBall, other_object, toi: float = 0.0) -> None:
        self._ball : PhysicsBall = ball
        self._other_object = other_object
        self._position: np.ndarray = np.zeros(
            2
        )  # point in space where the collision happens
        self._orientation: np.ndarray = np.zeros(
            2
        )  # normal of trajectory, direction after impact
        self._time_of_collision: float = (
            0.0  # in ms (time elapsed since start of the game)
        )
        self._toi: float = (
            toi  # Time of impact in seconds from the start of the current step
        )
        self._sound_manager: SoundManager = sound_manager

    @staticmethod
    def find_toi_ball_ball(b1: PhysicsBall, b2: PhysicsBall) -> float:
        delta_pos = b2.position - b1.position
        delta_velocity = b2.velocity - b1.velocity

        a = np.dot(delta_velocity, delta_velocity)
        if a < PhysicsBall.LIMIT:
            return float("inf")
        b = 2 * np.dot(delta_pos, delta_velocity)
        c = np.dot(delta_pos, delta_pos) - (2 * PhysicsBall.BALL_RADIUS)**2

        discriminant = b**2 - 4 * a * c
        if discriminant < 0:
            return float("inf")

        t = (-b - np.sqrt(discriminant)) / (2 * a)
        if t < 0 and c <= 0 and b < 0:
            return 0.0
        return t if t >= 0 else float("inf")

    @staticmethod
    def find_toi_ball_wall(ball: PhysicsBall, wall : "WallSegment") -> float:
        n = wall.normal # perpendicular vector going out of the wall
        distance = wall.distance_to_wall(ball.position) - PhysicsBall.BALL_RADIUS
        velocity_n = np.dot(ball.velocity, n) # scalar projection of the velocity on the normal
        if velocity_n >= 0: # if not negative, ball moving away from the wall (velocity is relative to the wall)
            return float("inf")
        if distance < 0:
            return 1e-9
        t = (
            -distance / velocity_n
        )  # velocity_n is negative. we want a positive time. (time = distance / velocity)
        if t < 0 and distance < 0:
            return 0.0
        return t
    

    def handle_collision(self) -> None:
        if isinstance(self._other_object, PhysicsBall):
            Collision.handle_ball_ball(self._ball, self._other_object)
            
            if self._sound_manager:
                self._sound_manager.play_sound("Ball_Ball")
        else:
            Collision.handle_ball_wall(self._ball, self._other_object)
            
            if self._sound_manager:
                self._sound_manager.play_sound("Ball_Cushion")


    @staticmethod
    def handle_ball_ball(b1 : "PhysicsBall | SimBall", b2 : "PhysicsBall | SimBall") -> None:

        delta_pos = b2.position - b1.position
        distance = np.linalg.norm(delta_pos)
        min_distance = 2 * PhysicsBall.BALL_RADIUS

        # avoid division by 0 if balls are perfectly centered
        if distance < PhysicsBall.LIMIT:
            collision_normal = np.array([1.0, 0.0])
            distance = min_distance
        else:
            collision_normal = delta_pos / distance

        # Push them apart if they are overlapping
        if distance < min_distance:
            overlap = min_distance - distance
            # Move them apart by half the overlap distance each along the collision normal
            correction = (overlap / 2 + 0.001) * collision_normal
            b1.position -= correction
            b2.position += correction

            # Update delta_pos and distance for impulse calculations
            delta_pos = b2.position - b1.position
            distance = min_distance

        v_rel = b1.velocity - b2.velocity
        v_rel_n = np.dot(v_rel, collision_normal)
        if v_rel_n <= 0:  # to not give them impulse if they're already moving apart
            return
        
        e = PhysicsBall.RESTITUTION_BALL
        if np.linalg.norm(v_rel) < 1.0:
            e = 0.99  # Basically perfectly elastic collision

        j_n = (1.0 + e) * v_rel_n / (2 / PhysicsBall.MASS) # Normal impulse (Standard bounce)
        t = np.array([collision_normal[1], collision_normal[0]]) # tangant vector to the movement (perpendicular)

        v_tan_1 = np.dot(b1.velocity, t) + (b1.angular_velocity[2] * PhysicsBall.BALL_RADIUS) # spin of first ball (tangant)
        v_tan_2 = np.dot(b2.velocity, t) - (b2.angular_velocity[2] * PhysicsBall.BALL_RADIUS) # spin of second ball (tangant)
        v_slide = v_tan_1 - v_tan_2 # relative sliding velocity at the point of contact between the balls

        MU_BALL = 0.04 # friction coeff between 2 polished balls
        j_t_max = -v_slide * (PhysicsBall.MASS / 7.0) # force needed to completely stop the balls from sliding

        max_friction = MU_BALL * j_n
        j_t = np.clip(j_t_max, -max_friction, max_friction) # grip (friction between the balls)
        # ^ limited by the normal force (Coulomb friction)

        impulse_vec = (j_n * collision_normal) + (j_t * t) # combined impulse
        b1.velocity -= impulse_vec / PhysicsBall.MASS
        b2.velocity += impulse_vec / PhysicsBall.MASS

        # "Throw" : the grip creates torque (transfer spin between balls)
        dwz_magnitude = (j_t * PhysicsBall.BALL_RADIUS) / PhysicsBall.INERTIA * 0.1
        b1.angular_velocity[2] += dwz_magnitude
        b2.angular_velocity[2] -= dwz_magnitude

        b1.is_moving = True
        b2.is_moving = True


    @staticmethod
    def handle_ball_wall(ball : "PhysicsBall", wall : "WallSegment") -> None:
        n = wall.normal
        
        overlap = PhysicsBall.BALL_RADIUS - wall.distance_to_wall(ball.position)
        if overlap > 0:
            ball.position += (overlap + 0.002) * n  # 2 mm buffer to make sure they're not overlapping anymore

        v_rel_n = np.dot(ball.velocity, n)
        if v_rel_n >= 0:
            return
        
        e = PhysicsBall.RESTITUTION_WALL
        j_n = -(1.0 + e) * v_rel_n * PhysicsBall.MASS # Normal bounce
        t = np.array([-n[1], n[0]]) # tangent along the wall
        v_tan = np.dot(ball.velocity, t) + (ball.angular_velocity[2] * PhysicsBall.BALL_RADIUS) # spin of ball (tangant)

        MU_WALL = 0.15 # friction coeff between wall and ball spin
        j_t_max = -v_tan * (PhysicsBall.MASS * 2.0 / 7.0) # max force to make the balls stop spinning

        max_friction = MU_WALL * j_n
        j_t = np.clip(j_t_max, -max_friction, max_friction) # grip between wall and ball

        impulse_vec = (j_n * n) + (j_t * t) # combined impulse
        ball.velocity += impulse_vec / PhysicsBall.MASS

        dwz = (j_t * PhysicsBall.BALL_RADIUS) / PhysicsBall.INERTIA * 0.1
        ball.angular_velocity[2] += dwz # grip created torque (throw)

        ball.is_moving = True



    def to_dict(self) -> dict:
        collision_dict = {
            "other_object": type(self._other_object).__name__,
            "position": self._position.tolist(),
            "time_of_collision": self._time_of_collision,
        }
        return collision_dict

    @classmethod
    def _create_heatmap_data(
        cls, other_object: str, position: np.ndarray, time_of_collision: int
    ) -> "Collision":
        new_collision = cls.__new__(cls)
        new_collision._other_object = other_object
        new_collision._position = position
        new_collision._time_of_collision = time_of_collision

        return new_collision

    @classmethod
    def from_dict(cls, data: dict) -> "Collision":
        return cls._create_heatmap_data(
            data["other_object"], np.array(data["position"]), data["time_of_collision"]
        )
