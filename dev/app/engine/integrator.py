from physics_objects import Ball
from table import Table
import numpy as np

class RK4:
    @staticmethod
    def f_variation(state_vector: np.ndarray, ball: Ball, table : Table) -> np.ndarray:
        """
        Calculates derivative of state Y based on intermediate RK4 coordinates.
        state_vector = [px, py, vx, vy, wx, wy, wz]
        Returns: [vx, vy, ax, ay, alpha_x, alpha_y, alpha_z].
        """

        v = state_vector[2:4]
        omega = state_vector[4:7]
        mu_r = table.MU_ROLLING
        mu_s = table.MU_SLIDING

        force, torque = ball.calculate_forces(v, omega, mu_s, mu_r)

        acceleration = force / ball.MASS
        angular_acceleration = torque / ball._inertia

        dY_dt = np.concatenate([
            v,                    # [vx, vy]
            acceleration,         # [ax, ay]
            angular_acceleration  # [alpha_x, alpha_y, alpha_z]
        ])

        return dY_dt


    @staticmethod
    def rk4_step(ball : Ball, dt : float):
        """Standard RK4 implementation using f_variation."""
        state_vector = np.concatenate([ball._position, ball._velocity, ball._angular_velocity])


        k1 = RK4.f_variation(state_vector, ball)

        state_k2 = state_vector + (dt / 2) * k1
        k2 = RK4.f_variation(state_k2, ball)

        state_k3 = state_vector + (dt / 2) * k2
        k3 = RK4.f_variation(state_k3, ball)


        state_k4 = state_vector + dt * k3
        k4 = RK4.f_variation(state_k4, ball)

        dY_dt = (k1 + 2*k2 + 2*k3 + k4) / 6.0
        state_vector_n = state_vector + dt * dY_dt


        ball._position = state_vector_n[0:2]
        ball._velocity = state_vector_n[2:4]
        ball._angular_velocity = state_vector_n[4:7]
        
        ball._state = np.concatenate([ball._position, ball._velocity, ball._angular_velocity])
