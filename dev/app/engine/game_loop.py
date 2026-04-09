import itertools
import numpy as np
from collisions import Collision
from integrator import RK4
from physics_objects import Ball, Cue
from table import WallSegment

class GameLoop:
    def __init__(self, balls: list[Ball], walls: list[WallSegment]):
        self.__balls = balls
        self.__walls = walls
        self._collisions : list[Collision] = []
        self._cue : Cue = Cue()

    def _get_collision_pairs(self):
        """
        All pairs of entities that can collide.
        """
        active_balls = [b for b in self.__balls if not b._is_pocketed]
        pairs = list(itertools.combinations(active_balls, 2))
        for ball in active_balls:
            for wall in self.__walls:
                pairs.append((ball, wall))
        return pairs

    def _fix_overlaps(self):

        active_balls = [b for b in self.__balls if not b._is_pocketed]
        for i in range(len(active_balls)):
            for j in range(i + 1, len(active_balls)):
                a, b = active_balls[i], active_balls[j]
                dp = b._position - a._position
                dist = np.linalg.norm(dp)
                
                if dist < 1e-6:
                    continue
                    
                penetration = 2 * b.BALL_RADIUS - dist
                if penetration > 1e-6:  
                    normal = dp / dist
                    correction = (penetration / 2.0 + 1e-6) * normal
                    a._position -= correction
                    b._position += correction
                    
                    dv = a._velocity - b._velocity
                    if np.dot(dv, normal) > 0:
                        Collision.resolve_collision(a, b)

    def update(self, dt: float):
        """
        Continuous collision detection loop.
        Moves simulation forward up to dt, pausing exactly 
        at points of intersection to resolve forces.
        """
        current_time = 0.0
        loop_iterations = 0
        
        while current_time < dt:
            loop_iterations += 1
            remaining_time = dt - current_time
            if remaining_time <= 1e-9:
                break
                
            colliding_pairs = []
            min_time_of_collision = float('inf')
            
            if loop_iterations > 100:
                break
                
            for entity_a, entity_b in self._get_collision_pairs():
                toi = Collision.find_time_of_collision(entity_a, entity_b)
                if toi is not None and toi < 1:
                    if toi < min_time_of_collision - 1e-6:
                        min_time_of_collision = toi
                        colliding_pairs = [(entity_a, entity_b)]
                    elif abs(toi - min_time_of_collision) <= 1e-6:
                            colliding_pairs.append((entity_a, entity_b))
                    self._collisions.append(Collision(entity_a, entity_b, self._cue))
                    
              
            if not colliding_pairs or min_time_of_collision >= remaining_time:
                step_dt = remaining_time
                collision = False
            else:
                step_dt = min_time_of_collision
                collision = True
                
            for ball in self.__balls:
                RK4.rk4_step(current_time, ball, step_dt)
                if np.linalg.norm(ball._velocity) < 0.01 or np.linalg.norm(ball._angular_velocity) < 0.01:
                    ball._is_moving = False
                    ball._velocity = np.zeros(2)
                    ball._angular_velocity = np.zeros(3)
                else:
                    ball._is_moving = True
                    

            
            if collision:
                for entity_a, entity_b in colliding_pairs:
                    Collision.resolve_collision(entity_a, entity_b)
            
            # Fix any overlaps that slipped through the TOI prediction
            self._fix_overlaps()
                
            current_time += step_dt

            