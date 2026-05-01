import numpy as np      
from support.physics_utils import BALL_RADIUS, K_STIFFNESS, C_DAMPING, MU_BALL_BALL
from support.game_objects import Ball, Wall

class CollisionResolver:
    @staticmethod
    def find_toi(ball_a, ball_b_or_wall) -> float | None:
        """
        Predicts Time of Impact to prevent tunneling.
        Solves for 't' where distance = 2R.
        """
        if isinstance(ball_a, Ball) and isinstance(ball_b_or_wall, Ball):
            return CollisionResolver._toi_ball_ball(ball_a, ball_b_or_wall)
        
        if isinstance(ball_a, Ball) and isinstance(ball_b_or_wall, Wall):
            return CollisionResolver._toi_ball_wall(ball_a, ball_b_or_wall)
            
        return None

    @staticmethod
    def _toi_ball_ball(ball_a, ball_b):
        """
        Predicts the Time of Impact (TOI) between two moving spheres.
        """
        dp = ball_b._position - ball_a._position
        dv = ball_b._velocity - ball_a._velocity

        a = np.dot(dv, dv)
        
        if a < 1e-12: # prevent division by zero
            return 1.0
            
        b = 2 * np.dot(dp, dv)
        c = np.dot(dp, dp) - (2 * BALL_RADIUS)**2
        
        # GHOSTING FIX: If balls are already explicitly overlapping (c <= 0) 
        # and they are moving towards each other (b < 0), they immediately collide at t=0!
        if c <= 0 and b < 0: # Ai (got stuck with overlapping balls)
            return 0.0

        radicand = b**2 - 4 * a * c

        if radicand < 0:
            return 1

        sq_root = np.sqrt(radicand)

        t = (-b - sq_root) / (2 * a)

        return float(t) if t >= 0 else 1
      
    @staticmethod
    def _toi_ball_wall(ball_a, wall):
        """
        Predicts the Time of Impact (TOI) between a ball and a static wall.
        """
       
        dp = ball_a._position - wall._start
        v = ball_a._velocity
        n = wall._normal
        
        
        v_n = np.dot(v, n) # Closing Speed

        # If v_n is positive or zero, the ball is moving away or parallel
        if v_n >= -1e-9:
            return 1.0

        scalar_dist = np.dot(dp, n)

        t = (BALL_RADIUS - scalar_dist) / v_n

        return float(t) if 0 <= t <= 1.0 else 1.0


    @staticmethod
    def resolve_collision(entity_a, entity_b):
        if isinstance(entity_a, Ball) and isinstance(entity_b, Ball):
            CollisionResolver.resolve_molecular(entity_a, entity_b)
        elif isinstance(entity_a, Ball) and isinstance(entity_b, Wall):
            CollisionResolver.resolve_wall(entity_a, entity_b)
            
    @staticmethod
    def resolve_wall(ball, wall):
        """Bounces the ball off a table cushion with friction interaction for spin transfer."""

        normal = wall._normal
        v_n = np.dot(ball.velocity, normal)
        
        if v_n >= 0:
            return # Ball is moving away from the wall
            
        e = 0.85 # Wall cushion Restitution

        speed_scale_factor = 1.0 + e
        impulse_mag = -speed_scale_factor * ball.MASS * v_n 
        impulse_normal = impulse_mag * normal
        
        
        r = BALL_RADIUS
        v_contact = ball.velocity + np.array([ r * ball.angular_velocity[2] * normal[1], -r * ball.angular_velocity[2] * normal[0]])
                                              
        tangent = v_contact - np.dot(v_contact, normal) * normal
        tangent_norm = np.linalg.norm(tangent)
        tangent = tangent / (tangent_norm + 1e-9)
        
        mu_wall = 0.15
        impulse_tangent = -(mu_wall * impulse_mag) * tangent

        ball.velocity += (impulse_normal + impulse_tangent) / ball.MASS
        
        wz_torque = -r * (normal[0] * impulse_tangent[1] - normal[1] * impulse_tangent[0])
        ball.angular_velocity += np.array([0.0, 0.0, wz_torque]) / ball._inertia

    @staticmethod
    def resolve_molecular(ball_a, ball_b):
        

        dp = ball_b._position - ball_a._position
        dist = np.linalg.norm(dp)
        
        # Division by zero safety
        if dist < 1e-9:
            return
            
        normal = dp / dist
        
        # Penetration depth
        delta = 2 * BALL_RADIUS - dist
        delta = np.maximum(delta, 0)
        
        # Relative velocity
        dv = ball_a.velocity - ball_b.velocity
        delta_dot = np.dot(dv, normal)
        
        # Check if balls are moving towards each other
        if delta_dot <= 0:
            return 
        
        k = K_STIFFNESS  
        c = C_DAMPING  
        
    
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
      
        r = BALL_RADIUS
        v_contact_a = ball_a.velocity + np.array([-r * ball_a.angular_velocity[2] * normal[1],  r * ball_a.angular_velocity[2] * normal[0]])
        v_contact_b = ball_b.velocity + np.array([ r * ball_b.angular_velocity[2] * normal[1],  -r * ball_b.angular_velocity[2] * normal[0]])
                                                  
        v_rel = v_contact_a - v_contact_b 
        tangent = v_rel - np.dot(v_rel, normal) * normal
        tangent_norm = np.linalg.norm(tangent)
        tangent = tangent / (tangent_norm + 1e-9)
        
        friction_coeff = MU_BALL_BALL
        impulse_tangent = (friction_coeff * impulse_mag) * tangent

        ball_a.velocity -= (impulse_normal + impulse_tangent) / ball_a.MASS
        ball_b.velocity += (impulse_normal + impulse_tangent) / ball_b.MASS
        

        wz_torque = -r * (normal[0] * impulse_tangent[1] - normal[1] * impulse_tangent[0])
        
        ang_impulse_a = np.array([0.0, 0.0, wz_torque])
        ang_impulse_b = np.array([0.0, 0.0, wz_torque])
        
        ball_a.angular_velocity += ang_impulse_a / ball_a._inertia
        ball_b.angular_velocity += ang_impulse_b / ball_b._inertia