import numpy as np
from physics_objects import Ball, Cue
from table import Table, WallSegment, Pocket
from settings_manager import SettingsManager
from typing import Final



class Collision: #VOIR DOC DRDAVEPOOL (ds conception) -> Pseudo code et formules, etc.
    STIFFNESS : Final[float] = 1e6
    DAMPING : Final[float] = 50.0
    MU_BALL_BALL : Final[float] = 0.1
    def __init__(self, ball : Ball, other_object : object, table : Table, cue : Cue) -> None:
        self._ball : Ball = ball
        self._other_object : object = other_object
        self._position : np.ndarray = np.zeros(2) # point in space where the collision happens
        self._orientation : np.ndarray = np.zeros(2) # angle at which the objects meet
        self._penetration : np.ndarray = np.zeros(2) # how much one object is "inside" the other
        self._table : Table = table
        self._cue : Cue = cue
        self._time_of_collision : int = 0 # in ms (time elapsed since start of the game)

    @property
    def ball(self) -> Ball:
        return self._ball
    
    @property
    def other_object(self) -> object:
        return self._other_object
    
    @property
    def position(self) -> np.ndarray:
        return self._position
    
    @property
    def orientation(self) -> np.ndarray:
        return self._orientation
    
    @property
    def penetration(self) -> np.ndarray:
        return self._penetration

    @property
    def time_of_collision(self) -> int:
        return self._time_of_collision
    

    def find_time_of_collision(self, ball_a, ball_b_or_wall) -> float | None:
        """
        Predicts Time of Impact to prevent tunneling.
        Solves for 't' where distance = 2R.
        """
        if isinstance(ball_a, Ball) and isinstance(ball_b_or_wall, Ball):
            return self._time_of_collision_bb(ball_a, ball_b_or_wall)
        
        if isinstance(ball_a, Ball) and isinstance(ball_b_or_wall, WallSegment):
            return self._time_of_collision_bw(ball_a, ball_b_or_wall)
            
        return None

    @staticmethod
    def _time_of_collision_bb(ball_a: Ball, ball_b: Ball):
        """
        Predicts the Time of Impact (TOI) between two moving spheres.
        """
        dp = ball_b._position - ball_a._position
        dv = ball_b._velocity - ball_a._velocity

        a = np.dot(dv, dv)
        
        if a < 1e-12: # prevent division by zero
            return 1.0
            
        b = 2 * np.dot(dp, dv)
        c = np.dot(dp, dp) - (2 * ball_a.BALL_RADIUS)**2
        
        # GHOSTING FIX: If balls are already explicitly overlapping (c <= 0) 
        # and they are moving towards each other (b < 0), they immediately collide at t=0
        if c <= 0 and b < 0: # Ai (got stuck with overlapping balls)
            return 0.0

        radicand = b**2 - 4 * a * c

        if radicand < 0:
            return 1

        sq_root = np.sqrt(radicand)

        t = (-b - sq_root) / (2 * a)

        return float(t) if t >= 0 else 1
    
      
    @staticmethod
    def _time_of_collision_bw(ball: Ball, wall: WallSegment):
        """
        Predicts the Time of Impact (TOI) between a ball and a static wall.
        """
       
        dp = ball._position - wall._start
        v = ball._velocity
        n = wall._normal
        
        
        v_n = np.dot(v, n) # Closing Speed

        # If v_n is positive or zero, the ball is moving away or parallel
        if v_n >= -1e-9:
            return 1.0

        scalar_dist = np.dot(dp, n)

        t = (ball.BALL_RADIUS - scalar_dist) / v_n

        return float(t) if 0 <= t <= 1.0 else 1.0


    @staticmethod
    def resolve_ball_wall_collision(ball: Ball, wall: WallSegment):

        normal = wall._normal
        v_n = np.dot(ball.velocity, normal)
        
        if v_n >= 0:
            return # Ball is moving away from the wall
            
        e = 0.85 # Wall cushion Restitution

        speed_scale_factor = 1.0 + e
        impulse_mag = -speed_scale_factor * ball.MASS * v_n 
        impulse_normal = impulse_mag * normal
        
        
        r = ball.BALL_RADIUS
        v_contact = ball.velocity + np.array([ r * ball.angular_velocity[2] * normal[1], -r * ball.angular_velocity[2] * normal[0]])
                                              
        tangent = v_contact - np.dot(v_contact, normal) * normal
        tangent_norm = np.linalg.norm(tangent)
        tangent = tangent / (tangent_norm + 1e-9)
        
        mu_wall = 0.15
        impulse_tangent = -(mu_wall * impulse_mag) * tangent

        ball.velocity += (impulse_normal + impulse_tangent) / ball.MASS
        
        wz_torque = -r * (normal[0] * impulse_tangent[1] - normal[1] * impulse_tangent[0])
        ball.angular_velocity += np.array([0.0, 0.0, wz_torque]) / ball.inertia


    @staticmethod
    def resolve_ball_ball_collision(ball_a: Ball, ball_b: Ball):
        

        dp = ball_b._position - ball_a._position
        dist = np.linalg.norm(dp)
        
        # Division by zero safety
        if dist < 1e-9:
            return
            
        normal = dp / dist
        
        # Penetration depth
        delta = 2 * ball_a.BALL_RADIUS - dist
        delta = np.maximum(delta, 0)
        
        # Relative velocity
        dv = ball_a.velocity - ball_b.velocity
        delta_dot = np.dot(dv, normal)
        
        # Check if balls are moving towards each other
        if delta_dot <= 0:
            return 
        
        k = Collision.STIFFNESS
        c = Collision.DAMPING  
        
    
        m_eff = (ball_a.MASS * ball_b.MASS) / (ball_a.MASS + ball_b.MASS)
        
        # Treat the collision as a damped harmonic oscillator to compute effective restitution instead of using a fixed restitution coefficient.
        # This allows for more realistic energy loss based on collision speed and material properties.
        # Formula found by Google Gemini (3 Flash)
        omega_d = np.sqrt(k / m_eff - (c / (2*m_eff))**2)
        contact_time = np.pi / omega_d
        e = np.exp(-(c / (2*m_eff)) * contact_time)
        e = np.clip(e, 0.0, 1.0) # Safety clamp
        
        impulse_mag = (1.0 + e) * delta_dot * m_eff
        impulse_normal = impulse_mag * normal
      
        r = ball_a.BALL_RADIUS
        v_contact_a = ball_a.velocity + np.array([-r * ball_a.angular_velocity[2] * normal[1],  r * ball_a.angular_velocity[2] * normal[0]])
        v_contact_b = ball_b.velocity + np.array([ r * ball_b.angular_velocity[2] * normal[1],  -r * ball_b.angular_velocity[2] * normal[0]])
                                                  
        v_rel = v_contact_a - v_contact_b 
        tangent = v_rel - np.dot(v_rel, normal) * normal
        tangent_norm = np.linalg.norm(tangent)
        tangent = tangent / (tangent_norm + 1e-9)
        
        friction_coeff = Collision.MU_BALL_BALL
        impulse_tangent = (friction_coeff * impulse_mag) * tangent

        ball_a.velocity -= (impulse_normal + impulse_tangent) / ball_a.MASS
        ball_b.velocity += (impulse_normal + impulse_tangent) / ball_b.MASS
        

        wz_torque = -r * (normal[0] * impulse_tangent[1] - normal[1] * impulse_tangent[0])
        
        ang_impulse_a = np.array([0.0, 0.0, wz_torque])
        ang_impulse_b = np.array([0.0, 0.0, wz_torque])
        
        ball_a.angular_velocity += ang_impulse_a / ball_a._inertia
        ball_b.angular_velocity += ang_impulse_b / ball_b._inertia


    def handle_collision(self, ball) -> None: #RK4
        if isinstance(self._other_object, Ball):
            self.resolve_ball_ball_collision(ball, self._other_object)

        elif isinstance(self._other_object, WallSegment):
            self.resolve_ball_wall_collision(ball, self._other_object)

        elif isinstance(self._other_object, Pocket):
            self._table.handle_ball_pocketed(self._ball)

        elif isinstance(self._other_object, Cue):
            self._cue.strike(self.ball)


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
    def from_dict(cls, data : dict) -> Collision:
        return cls._create_heatmap_data(
            data["other_object"],
            np.array(data["position"]),
            data["time_of_collision"]
        )