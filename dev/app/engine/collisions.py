import numpy as np
from physics_objects import Ball, Cue



class Collision: 
    def __init__(self, ball : Ball, other_object : object) -> None:
        self._ball : Ball = ball
        self._other_object : object = other_object
        self._position : np.ndarray = np.zeros(2) # point in space where the collision happens
        self._orientation : np.ndarray = np.zeros(2) # angle at which the objects meet
        self._penetration : float = 0.0 # how far one object is "inside" the other
        self._cue : Cue = Cue()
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
    
    @orientation.setter
    def orientation(self, array: np.ndarray) -> None:
        self._orientation = array
    
    @property
    def penetration(self) -> np.ndarray:
        return self._penetration
    
    @penetration.setter
    def penetration(self, array: np.ndarray) -> None:
        self._penetration = array

    @property
    def time_of_collision(self) -> int:
        return self._time_of_collision
    
    @time_of_collision.setter
    def time_of_collision(self, time : int) -> None:
        self._time_of_collision = time

    
    def handle_ball_pocketed(self, ball : Ball) -> None:
        pass # from game_rules (?)
        # changes ball.is_pocketed

    def handle_collision(self) -> None:
        from pool_table import WallSegment, Pocket

        def cross_product(u, v):
            return u[0]*v[1] - u[1]*v[0]
        
        if isinstance(self._other_object, Ball): # Ball-Ball
            a : Ball = self.ball
            b : Ball = self.other_object
            n = self.orientation

            e = Ball.RESTITUTION_BALL
            v_rel = a.velocity - b.velocity
            v_rel_n = np.dot(v_rel, n)
            if v_rel_n < 0:
                return
            
            j_n = -(1 + e) * v_rel_n * Ball.MASS / 2

            a.velocity += (j_n / Ball.MASS) * n
            b.velocity -= (j_n / Ball.MASS) * n
            
            r_a = n * Ball.BALL_RADIUS # vector pointing from the center of the ball to the contact point
            r_b = -n * Ball.BALL_RADIUS # vector pointing from the center of the ball to the contact point
            
            v_contact_a = a.velocity + np.array([-a.angular_velocity[1] * r_a[1], a.angular_velocity[1] * r_a[0]])
            v_contact_b = b.velocity + np.array([-b.angular_velocity[1] * r_b[1], b.angular_velocity[1] * r_b[0]])
            v_slip_vec = v_contact_a - v_contact_b
            v_slip_tan = v_slip_vec - np.dot(v_slip_vec, n) * n
            slip_speed = np.linalg.norm(v_slip_tan)

            if slip_speed > Ball.LIMIT:
                t_hat = -v_slip_tan / slip_speed # unit vector of direction opposing the slip at contact
                j_t_max = slip_speed / (2 / Ball.MASS + 2 * Ball.BALL_RADIUS**2 / Ball.INERTIA)
                j_t = min(j_t_max, Ball.MU_SPIN * abs(j_n)) # Coulomb cap

                a.velocity += (j_t / Ball.MASS) * t_hat
                b.velocity -= (j_t / Ball.MASS) * t_hat
                a.angular_velocity[1] += cross_product(r_a, j_t * t_hat) / Ball.INERTIA
                b.angular_velocity[1] -= cross_product(r_b, j_t * t_hat) / Ball.INERTIA

            # Side spin
            side_transfer = (a.side_spin - b.side_spin) * Ball.MU_SPIN * 0.1
            a.angular_velocity[1] -= side_transfer
            b.angular_velocity[1] += side_transfer 

            # Correct penetration (push overlapping balls away from eachother)
            slop = 0.001 # prevent vibrations
            percent = 0.5 # smoothens out correction and avoids overcorrecting
            magnitude = max(self.penetration - slop, 0.0) * percent
            correction = (magnitude / 2) * n
            a.position += correction 
            b.position -= correction 


        elif isinstance(self._other_object, WallSegment): # Ball-Wall
            ball = self.ball
            n = self._orientation
            v_n = np.dot(ball.velocity, n)
            if v_n > 0:
                return
            
            e = Ball.RESTITUTION_WALL
            j_n  = -(1 + e) * v_n * Ball.MASS
            ball.velocity += (j_n / Ball.MASS) * n
            r_contact = -n * Ball.BALL_RADIUS # from center of ball to contact point
            ball.angular_velocity[1] += cross_product(r_contact, j_n * n) / Ball.INERTIA

            v_contact = ball.velocity + np.array([-ball.angular_velocity[0] * r_contact[1], ball.angular_velocity[0] * r_contact[0]])
            v_slip_tan = v_contact - np.dot(v_contact, n) * n
            slip_speed = np.linalg.norm(v_slip_tan)

            if slip_speed > Ball.LIMIT:
                t_hat = -v_slip_tan / slip_speed # unit vector of direction opposing the slip at contact
                j_t_max = slip_speed / (1 / Ball.MASS + Ball.BALL_RADIUS**2 / Ball.INERTIA)
                j_t = min(j_t_max, Ball.MU_SPIN * abs(j_n)) # Coulomb cap

                ball.velocity += (j_t / Ball.MASS) * t_hat
                ball.angular_velocity[0] += cross_product(r_contact, j_t * t_hat) / Ball.INERTIA

            # side spin on wall makes anlge wider/narrower
            side_throw = ball.side_spin * Ball.BALL_RADIUS * Ball.MU_SPIN * abs(j_n) # force that veers the ball of the intented trajectory
            along_wall = np.array([-n[1], n[0]])
            ball.velocity += side_throw * along_wall / Ball.MASS
            ball.angular_velocity[0] += ball.angular_velocity[1] * 0.3
            ball.angular_velocity[1] *= 0.7

            # Correct penetration (push overlapping balls away from eachother)
            slop = 0.01 # prevent vibrations
            percent = 0.04 # smoothens out correction and avoids overcorrecting
            ball.position += max(self.penetration - slop, 0.0) * percent * n


        elif isinstance(self._other_object, Pocket): # Ball-Pocket
            self.handle_ball_pocketed(self._ball)


        elif isinstance(self._other_object, Cue): # Strike
            self._cue.strike(self.ball)


    def to_dict(self) -> dict:
        collision_dict = {
            "other_object" : type(self._other_object).__name__,
            "position" : self._position.tolist(),
            "time_of_collision" : self._time_of_collision
        }
        return collision_dict
    
    @classmethod
    def _create_heatmap_data(cls, other_object : str, position : np.ndarray, time_of_collision : int) -> Collision:
        new_collision = cls.__new__(cls)
        new_collision._other_object = other_object
        new_collision._position = position
        new_collision._time_of_collision = time_of_collision

        return new_collision
    
    @classmethod
    def from_dict(cls, data : dict) -> Collision:
        return cls._create_heatmap_data(
            data["other_object"],
            np.ndarray(data["position"]),
            data["time_of_collision"]
        )