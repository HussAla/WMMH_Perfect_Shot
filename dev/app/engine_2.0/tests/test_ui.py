import sys
import os
import math
import pygame
import numpy as np
from typing import List, Tuple

sys.path.append(os.path.join(os.path.dirname(__file__), '..'))

from support.game_objects import Ball, Table, Cue
from support.physics_utils import BALL_RADIUS
from core.engine import PhysicsEngine

# Constantes visuelles
PIXELS_PER_METER = 400
WINDOW_BACKGROUND_COLOR = (30, 35, 40)
TABLE_FELT_COLOR = (35, 110, 180)
RAIL_COLOR = (20, 25, 30)
WHITE_COLOR = (255, 255, 255)

class GameUI:
    def __init__(self) -> None:
        pygame.init()
        self.table = Table()
        
        # Configuration spatiale
        self.table_width_pixels = int(self.table._width * PIXELS_PER_METER)
        self.table_height_pixels = int(self.table._height * PIXELS_PER_METER)
        self.side_panel_width = 350
        
        window_width = self.table_width_pixels + self.side_panel_width
        window_height = self.table_height_pixels
        self.screen = pygame.display.set_mode((window_width, window_height))
        pygame.display.set_caption("Moteur Physique RK4 - Pool")
        
        self.clock = pygame.time.Clock()
        self.font_standard = pygame.font.SysFont("Arial", 20)
        self.font_bold = pygame.font.SysFont("Arial", 24, bold=True)
        
        # États de jeu
        self.game_state = "AIMING" # "AIMING", "CHARGING", "SIMULATING"
        self.shot_power = 0.0
        self.aim_direction = np.array([1.0, 0.0])
        self.spin_offset = np.array([0.0, 0.0])
        
        # Variables de contrôle souris
        self.mouse_start_charge_position = (0, 0)
        self.maximum_power_velocity = 6.0 # Vitesse max en m/s

        self.balls: List[Ball] = []
        self.physics_engine = None
        self.initialize_rack()

    def initialize_rack(self) -> None:
        """Replace les billes en formation standard de jeu de la 8."""
        self.balls.clear()
        
        center_y = self.table._height / 2.0
        
        # Bille Blanche (Cue Ball)
        cue_ball = Ball(number=0, ball_position=np.array([self.table._width * 0.25, center_y]))
        self.balls.append(cue_ball)

        # Triangle
        start_x = self.table._width * 0.70
        spacing = BALL_RADIUS * 2.01 
        
        ball_index = 1
        for row_index in range(5):
            for column_index in range(row_index + 1):
                position_x = start_x + row_index * spacing * math.cos(math.pi / 6.0)
                position_y = center_y - (row_index * spacing / 2.0) + column_index * spacing
                self.balls.append(Ball(number=ball_index, ball_position=np.array([position_x, position_y])))
                ball_index += 1

        self.physics_engine = PhysicsEngine(balls=self.balls, walls=self.table._wall_segments)
        self.game_state = "AIMING"

    def handle_input_events(self) -> bool:
        """Gère les entrées clavier et souris de manière asynchrone."""
        mouse_position_x, mouse_position_y = pygame.mouse.get_pos()
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
                
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    self.initialize_rack()
                    
            if event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == 1: # Clic gauche
                    self.process_left_click_down(mouse_position_x, mouse_position_y)
                    
            if event.type == pygame.MOUSEBUTTONUP:
                if event.button == 1:
                    self.process_left_click_up()

        # Actualisation continue pendant la visée ou la charge
        if self.game_state == "AIMING" and mouse_position_x < self.table_width_pixels:
            self.update_aiming_direction(mouse_position_x, mouse_position_y)
            
        elif self.game_state == "CHARGING":
            self.update_shot_power(mouse_position_x, mouse_position_y)

        return True

    def process_left_click_down(self, mouse_position_x: int, mouse_position_y: int) -> None:
        """Transition de la visée vers la charge d'énergie."""
        if self.game_state == "AIMING":
            # Si on clique sur le panel de spin, on ajuste le spin
            spin_center_x = self.table_width_pixels + 175
            spin_center_y = 300
            spin_radius = 80
            
            distance_to_spin_center = math.hypot(mouse_position_x - spin_center_x, mouse_position_y - spin_center_y)
            if distance_to_spin_center <= spin_radius:
                self.spin_offset[0] = ((mouse_position_x - spin_center_x) / spin_radius) * BALL_RADIUS
                self.spin_offset[1] = (-(mouse_position_y - spin_center_y) / spin_radius) * BALL_RADIUS
            elif mouse_position_x < self.table_width_pixels:
                # Sinon on commence à reculer la queue
                self.game_state = "CHARGING"
                self.mouse_start_charge_position = (mouse_position_x, mouse_position_y)
                self.shot_power = 0.0

    def process_left_click_up(self) -> None:
        """Déclenche la frappe et passe en mode simulation."""
        if self.game_state == "CHARGING":
            if self.shot_power > 0.1:
                self.execute_shot()
            else:
                self.game_state = "AIMING"

    def update_aiming_direction(self, mouse_position_x: int, mouse_position_y: int) -> None:
        """Calcule le vecteur unitaire de visée."""
        cue_ball = self.balls[0]
        if cue_ball._is_pocketed: return
        
        target_x = mouse_position_x / PIXELS_PER_METER
        target_y = mouse_position_y / PIXELS_PER_METER
        
        vector_x = target_x - cue_ball._position[0]
        vector_y = target_y - cue_ball._position[1]
        
        vector_length = math.hypot(vector_x, vector_y)
        if vector_length > 0.001:
            self.aim_direction = np.array([vector_x / vector_length, vector_y / vector_length])

    def update_shot_power(self, mouse_position_x: int, mouse_position_y: int) -> None:
        """Calcule la puissance en fonction du recul de la souris."""
        # Calcul du recul projeté sur l'axe de visée
        delta_x = mouse_position_x - self.mouse_start_charge_position[0]
        delta_y = mouse_position_y - self.mouse_start_charge_position[1]
        
        # Dot product pour savoir combien on a tiré "en arrière" par rapport à la visée
        pullback_distance = -(delta_x * self.aim_direction[0] + delta_y * self.aim_direction[1])
        
        # Conversion pixels en puissance brute (100 pixels = vitesse max)
        power_ratio = max(0.0, min(1.0, pullback_distance / 200.0))
        self.shot_power = power_ratio * self.maximum_power_velocity

    def execute_shot(self) -> None:
        cue_ball = self.balls[0]
        if cue_ball._is_pocketed: return
        
        cue_stick = Cue()
        cue_stick.set_shot_params(force=self.shot_power, orientation=self.aim_direction, hit_offset=self.spin_offset)
        cue_stick.strike(cue_ball)
        
        self.game_state = "SIMULATING"
        self.shot_power = 0.0

    def update_physics(self, delta_time: float) -> None:
        if self.game_state != "SIMULATING": return
        
        # Sécurité pour éviter les sauts temporels en cas de lag
        capped_delta_time = min(delta_time, 0.05)
        self.physics_engine.update(capped_delta_time)
        
        # Gestion des poches
        for current_ball in self.balls[:]:
            if not current_ball._is_pocketed:
                for pocket in self.table._pockets:
                    distance = np.linalg.norm(current_ball._position - pocket._position)
                    if distance < pocket._radius * 0.7:
                        current_ball._is_pocketed = True
                        if current_ball in self.physics_engine.balls:
                            self.physics_engine.balls.remove(current_ball)

        # Vérification d'arrêt complet du système
        active_balls = [b for b in self.physics_engine.balls if b._is_moving]
        if len(active_balls) == 0:
            self.game_state = "AIMING"
            self.respawn_cue_ball_if_needed()

    def respawn_cue_ball_if_needed(self) -> None:
        cue_ball = self.balls[0]
        if cue_ball._is_pocketed:
            cue_ball._position = np.array([self.table._width * 0.25, self.table._height / 2.0])
            cue_ball._velocity = np.zeros(2)
            cue_ball._angular_velocity = np.zeros(3)
            cue_ball._is_pocketed = False
            self.physics_engine.balls.append(cue_ball)

    def render(self) -> None:
        self.screen.fill(RAIL_COLOR)
        
        # Tapis
        pygame.draw.rect(self.screen, TABLE_FELT_COLOR, (0, 0, self.table_width_pixels, self.table_height_pixels))
        
        # Trous
        for pocket in self.table._pockets:
            pocket_x = int(pocket._position[0] * PIXELS_PER_METER)
            pocket_y = int(pocket._position[1] * PIXELS_PER_METER)
            pocket_radius = int(pocket._radius * PIXELS_PER_METER)
            pygame.draw.circle(self.screen, (10, 10, 15), (pocket_x, pocket_y), pocket_radius)

        # Billes
        ball_colors = [(255, 255, 255), (220, 200, 0), (20, 20, 200), (220, 20, 20), (128, 0, 128), (255, 140, 0), (0, 128, 0), (128, 0, 0), (20, 20, 20)]
        for current_ball in self.physics_engine.balls:
            if current_ball._is_pocketed: continue
            
            pixel_x = int(current_ball._position[0] * PIXELS_PER_METER)
            pixel_y = int(current_ball._position[1] * PIXELS_PER_METER)
            pixel_radius = int(BALL_RADIUS * PIXELS_PER_METER)
            
            color_index = current_ball._number if current_ball._number < len(ball_colors) else 1
            if current_ball._number > 8: color_index = current_ball._number - 8 # Rayées utilisent les mêmes couleurs de base
            
            # Ombre
            pygame.draw.circle(self.screen, (20, 60, 100), (pixel_x + 3, pixel_y + 3), pixel_radius)
            # Bille
            pygame.draw.circle(self.screen, ball_colors[color_index], (pixel_x, pixel_y), pixel_radius)
            # Indicateur de rotation visuelle
            rotation_angle = current_ball._angular_velocity[2] # Rendu simplifié du spin
            end_line_x = pixel_x + pixel_radius * math.cos(rotation_angle)
            end_line_y = pixel_y + pixel_radius * math.sin(rotation_angle)
            pygame.draw.line(self.screen, WHITE_COLOR, (pixel_x, pixel_y), (end_line_x, end_line_y), 1)

        # Aides à la visée et indicateur de queue
        cue_ball = self.balls[0]
        if not cue_ball._is_pocketed and (self.game_state == "AIMING" or self.game_state == "CHARGING"):
            cue_pixel_x = int(cue_ball._position[0] * PIXELS_PER_METER)
            cue_pixel_y = int(cue_ball._position[1] * PIXELS_PER_METER)
            
            # Ligne de visée (Laser)
            end_laser_x = cue_pixel_x + int(self.aim_direction[0] * 2000)
            end_laser_y = cue_pixel_y + int(self.aim_direction[1] * 2000)
            pygame.draw.line(self.screen, (255, 255, 255, 100), (cue_pixel_x, cue_pixel_y), (end_laser_x, end_laser_y), 1)
            
            # Queue de billard reculant selon la puissance
            pullback_pixels = int((self.shot_power / self.maximum_power_velocity) * 100) + 10
            start_cue_x = cue_pixel_x - int(self.aim_direction[0] * pullback_pixels)
            start_cue_y = cue_pixel_y - int(self.aim_direction[1] * pullback_pixels)
            end_cue_x = cue_pixel_x - int(self.aim_direction[0] * (pullback_pixels + 300))
            end_cue_y = cue_pixel_y - int(self.aim_direction[1] * (pullback_pixels + 300))
            
            pygame.draw.line(self.screen, (180, 130, 80), (start_cue_x, start_cue_y), (end_cue_x, end_cue_y), 6)

        # Panneau UI Latéral
        ui_panel_rectangle = pygame.Rect(self.table_width_pixels, 0, self.side_panel_width, self.table_height_pixels)
        pygame.draw.rect(self.screen, WINDOW_BACKGROUND_COLOR, ui_panel_rectangle)
        
        status_text = self.font_bold.render(f"ETAT: {self.game_state}", True, (100, 255, 100))
        self.screen.blit(status_text, (self.table_width_pixels + 20, 30))
        
        instruction_text = self.font_standard.render("Clic Gauche et glisser en arrière", True, WHITE_COLOR)
        self.screen.blit(instruction_text, (self.table_width_pixels + 20, 80))

        power_text = self.font_standard.render(f"Vitesse: {self.shot_power:.2f} m/s", True, (200, 200, 255))
        self.screen.blit(power_text, (self.table_width_pixels + 20, 120))

        # Interface de Spin (English)
        spin_center = (self.table_width_pixels + 175, 300)
        spin_radius = 80
        pygame.draw.circle(self.screen, (40, 45, 50), spin_center, spin_radius)
        pygame.draw.circle(self.screen, (100, 100, 110), spin_center, spin_radius, 2)
        
        pointer_x = spin_center[0] + int((self.spin_offset[0] / BALL_RADIUS) * spin_radius)
        pointer_y = spin_center[1] - int((self.spin_offset[1] / BALL_RADIUS) * spin_radius)
        pygame.draw.circle(self.screen, (255, 50, 50), (pointer_x, pointer_y), 6)
        
        spin_label = self.font_standard.render("Point d'impact (Spin)", True, WHITE_COLOR)
        self.screen.blit(spin_label, (self.table_width_pixels + 100, 190))

        pygame.display.flip()

    def run_main_loop(self) -> None:
        running = True
        while running:
            delta_time_seconds = self.clock.tick(60) / 1000.0
            
            running = self.handle_input_events()
            self.update_physics(delta_time_seconds)
            self.render()
            
        pygame.quit()
        sys.exit()

if __name__ == "__main__":
    app = GameUI()
    app.run_main_loop()