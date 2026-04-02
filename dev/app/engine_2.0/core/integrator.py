from support.game_objects import Ball
import numpy as np
from support.physics_utils import BALL_MASS

class Integrator:
    @staticmethod
    def f_variation(state_vector: np.ndarray, ball: Ball) -> np.ndarray:
        """
        Calculates derivative of state Y based on intermediate RK4 coordinates.
        state_vector = [px, py, vx, vy, wx, wy, wz]
        Returns: [vx, vy, ax, ay, alpha_x, alpha_y, alpha_z].
        """

        v = state_vector[2:4]
        omega = state_vector[4:7]

        force, torque = ball.calculate_forces(v, omega)

        acceleration = force / BALL_MASS
        angular_acceleration = torque / ball._inertia

        dY_dt = np.concatenate([
            v,                    # [vx, vy]
            acceleration,         # [ax, ay]
            angular_acceleration  # [alpha_x, alpha_y, alpha_z]
        ])

        return dY_dt


    @staticmethod
    def rk4_step(t, ball, dt):
        """Standard RK4 implementation using f_variation."""
        state_vector = np.concatenate([ball._position, ball._velocity, ball._angular_velocity])


        k1 = Integrator.f_variation(state_vector, ball)

        state_k2 = state_vector + (dt / 2) * k1
        k2 = Integrator.f_variation(state_k2, ball)

        state_k3 = state_vector + (dt / 2) * k2
        k3 = Integrator.f_variation(state_k3, ball)


        state_k4 = state_vector + dt * k3
        k4 = Integrator.f_variation(state_k4, ball)

        dY_dt = (k1 + 2*k2 + 2*k3 + k4) / 6.0
        state_vector_n = state_vector + dt * dY_dt


        ball._position = state_vector_n[0:2]
        ball._velocity = state_vector_n[2:4]
        ball._angular_velocity = state_vector_n[4:7]
        
        ball._state = np.concatenate([ball._position, ball._velocity, ball._angular_velocity])
