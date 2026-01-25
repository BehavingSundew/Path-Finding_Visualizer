import pygame
import math
import random
from collections import deque

# --- Constants ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 800
DARK_BG = (30, 30, 30)
WHITE = (255, 255, 255)
HOVER_COLOR = (200, 200, 200)
OBSTACLE_COLOR = (128, 128, 128)
START_COLOR = (0, 255, 0)  # Green
DEST_COLOR = (255, 0, 0)  # Red
TEXT_COLOR = (255, 255, 255)
CELL_BORDER_WIDTH = 1

# --- UI Helper ---
def draw_button(screen, rect, text, font, mouse_pos, base_color=(50, 150, 255)):
    """
    Draws a button with a breathing outline/text effect.
    On hover, it becomes solid with a filled BLACK background.
    """
    is_hovered = rect.collidepoint(mouse_pos)

    target_surf = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)

    if is_hovered:
        pygame.draw.rect(screen, (0, 0, 0), rect, border_radius=15)
        pygame.draw.rect(screen, WHITE, rect, 2, border_radius=15)
        text_surf = font.render(text, True, WHITE)
        text_rect = text_surf.get_rect(center=rect.center)
        screen.blit(text_surf, text_rect)

    else:
        time = pygame.time.get_ticks()
        alpha = int(150 + 100 * math.sin(time / 300.0))
        breathing_color = (255, 255, 255, alpha)

        pygame.draw.rect(target_surf, breathing_color, (0, 0, rect.width, rect.height), 2, border_radius=15)

        text_raw = font.render(text, True, WHITE)
        text_alpha = pygame.Surface(text_raw.get_size(), pygame.SRCALPHA)
        text_alpha.fill((255, 255, 255, alpha))
        text_raw.blit(text_alpha, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

        text_rect = text_raw.get_rect(center=(rect.width // 2, rect.height // 2))
        target_surf.blit(text_raw, text_rect)

        screen.blit(target_surf, rect.topleft)


def draw_static_prompt(screen, text, font, center_pos):
    """Draws a solid, stationary prompt with a background."""
    text_surf = font.render(text, True, WHITE)
    rect = text_surf.get_rect(center=center_pos)

    bg_rect = rect.inflate(20, 10)
    s = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
    s.fill((0, 0, 0, 150))
    screen.blit(s, bg_rect.topleft)

    screen.blit(text_surf, rect)


def draw_breathing_prompt(screen, text, font, center_pos):
    """Draws text that pulses in and out of visibility."""
    text_surf = font.render(text, True, WHITE)
    alpha_surf = pygame.Surface(text_surf.get_size(), pygame.SRCALPHA)

    time = pygame.time.get_ticks()
    alpha = int(152.5 + 102.5 * math.sin(time / 300.0))

    alpha_surf.fill((255, 255, 255, alpha))
    text_surf.blit(alpha_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    rect = text_surf.get_rect(center=center_pos)

    bg_rect = rect.inflate(20, 10)
    s = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
    s.fill((0, 0, 0, 150))
    screen.blit(s, bg_rect.topleft)

    screen.blit(text_surf, rect)

def draw_redo_button(screen, rect, mouse_pos, font):
    """Draws a Restart button top-right. Low alpha normally, full alpha on hover."""
    is_hovered = rect.collidepoint(mouse_pos)
    alpha = 255 if is_hovered else 80

    # Updated text to "Restart"
    text_raw = font.render("Restart", True, WHITE)

    alpha_surf = pygame.Surface(text_raw.get_size(), pygame.SRCALPHA)
    alpha_surf.fill((255, 255, 255, alpha))

    text_final = text_raw.copy()
    text_final.blit(alpha_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    text_rect = text_final.get_rect(topright=(rect.right, rect.top))
    screen.blit(text_final, text_rect)

# --- Popup Helper ---
def draw_popup(screen, popup_rect, dropdown_rect, start_btn_rect, options, selected_idx, is_open, mouse_pos, font):
    """
    Draws the algorithm selection popup with a dropdown and start button.
    """
    # 1. Background Box (Modal)
    pygame.draw.rect(screen, (40, 40, 40), popup_rect, border_radius=15)
    pygame.draw.rect(screen, WHITE, popup_rect, 2, border_radius=15)

    # Title
    title_surf = font.render("Select Algorithm", True, WHITE)
    title_rect = title_surf.get_rect(center=(popup_rect.centerx, popup_rect.top + 40))
    screen.blit(title_surf, title_rect)

    # 2. Dropdown Main Box
    pygame.draw.rect(screen, (20, 20, 20), dropdown_rect, border_radius=5)
    pygame.draw.rect(screen, WHITE, dropdown_rect, 1, border_radius=5)

    # Selected Text
    current_text = options[selected_idx]
    text_surf = font.render(current_text, True, WHITE)
    text_rect = text_surf.get_rect(midleft=(dropdown_rect.left + 10, dropdown_rect.centery))
    screen.blit(text_surf, text_rect)

    # Arrow Icon
    arrow_points = [(dropdown_rect.right - 20, dropdown_rect.centery - 5),
                    (dropdown_rect.right - 10, dropdown_rect.centery - 5),
                    (dropdown_rect.right - 15, dropdown_rect.centery + 5)]
    pygame.draw.polygon(screen, WHITE, arrow_points)

    # 3. Start Button
    # We reuse draw_button for consistency
    draw_button(screen, start_btn_rect, "Start", font, mouse_pos, base_color=(50, 200, 50))

    # 4. Dropdown Options (Draw Last so they appear on top)
    if is_open:
        # Calculate height based on options
        option_height = dropdown_rect.height
        total_height = option_height * len(options)
        menu_rect = pygame.Rect(dropdown_rect.left, dropdown_rect.bottom, dropdown_rect.width, total_height)

        # Background
        pygame.draw.rect(screen, (30, 30, 30), menu_rect)
        pygame.draw.rect(screen, WHITE, menu_rect, 1)

        for i, option in enumerate(options):
            opt_rect = pygame.Rect(dropdown_rect.left, dropdown_rect.bottom + i * option_height, dropdown_rect.width,
                                   option_height)

            # Hover effect on options
            if opt_rect.collidepoint(mouse_pos):
                pygame.draw.rect(screen, (60, 60, 60), opt_rect)

            opt_text = font.render(option, True, WHITE)
            opt_text_rect = opt_text.get_rect(midleft=(opt_rect.left + 10, opt_rect.centery))
            screen.blit(opt_text, opt_text_rect)
            pygame.draw.line(screen, (100, 100, 100), opt_rect.bottomleft, opt_rect.bottomright)

class GridMap:
    def __init__(self, rows, cols):
        self.rows = rows
        self.cols = cols
        self.cell_width = SCREEN_WIDTH // cols
        self.cell_height = SCREEN_HEIGHT // rows
        self.cells = []
        self.init_cells()

        # Logic State
        self.obstacle_cells = []
        self.start_cell = None
        self.dest_cell = None

        # Search State
        self.bfs_map = {}
        self.max_distance = 0

        # Pathfinding State
        self.all_shortest_paths = []  # List of lists (paths)
        self.path_colors = []  # Stores a unique color for each path

        # Animation State
        self.animating_obstacles = False
        self.animating_start = False
        self.animating_dest = False

        self.current_distance_layer = 1
        self.layer_cells = []
        self.text_scale = 0.0

        self.path_draw_index = 0

        self.pop_scale = 1.0
        self.pop_phase = 'growing'
        self.visibility_mode = 'all'
        self.hovered_cell = None

        self.font = pygame.font.SysFont("Arial", int(self.cell_height * 0.4))

    def init_cells(self):
        for r in range(self.rows):
            row_data = []
            for c in range(self.cols):
                target_x = c * self.cell_width
                target_y = r * self.cell_height
                start_y = random.randint(-800, -50)
                cell = {
                    'rect': pygame.Rect(target_x, start_y, self.cell_width, self.cell_height),
                    'target_y': target_y,
                    'target_x': target_x,
                    'speed': 0,
                    'landed': False,
                    'type': 'empty',
                    'color': DARK_BG,
                    'scale': 1.0,
                    'dist_text': None
                }
                row_data.append(cell)
            self.cells.append(row_data)

    def generate_obstacles(self, percentage):
        total_cells = self.rows * self.cols
        num_obstacles = math.ceil((percentage / 100) * total_cells)
        all_indices = [(r, c) for r in range(self.rows) for c in range(self.cols)]
        self.obstacle_cells = random.sample(all_indices, num_obstacles)
        self.animating_obstacles = True
        self.pop_phase = 'growing'
        self.pop_scale = 1.0

    def toggle_obstacle(self, r, c):
        """Manually toggles a cell state between obstacle and empty."""
        if (r, c) in self.obstacle_cells:
            self.obstacle_cells.remove((r, c))
            self.cells[r][c]['type'] = 'empty'
            self.cells[r][c]['color'] = DARK_BG
        else:
            self.obstacle_cells.append((r, c))
            self.cells[r][c]['type'] = 'obstacle'
            self.cells[r][c]['color'] = OBSTACLE_COLOR

    def get_cell_from_pos(self, x, y):
        c = x // self.cell_width
        r = y // self.cell_height
        if 0 <= r < self.rows and 0 <= c < self.cols:
            return r, c
        return None

    def is_valid_selection(self, r, c, mode):
        if mode == 'manual_obstacle': return True
        if (r, c) in self.obstacle_cells: return False

        if mode == 'start':
            return r == 0
        elif mode == 'dest':
            min_r = (self.rows // 2) + 1
            min_c = math.floor((2 * self.cols) / 3) + 1
            valid_region = (r >= min_r and c >= min_c)
            not_start = ((r, c) != self.start_cell)
            return valid_region and not_start
        return False

    def set_start_cell(self, r, c):
        self.start_cell = (r, c)
        self.animating_start = True
        self.pop_phase = 'growing'
        self.pop_scale = 1.0
        self.hovered_cell = None

    def set_dest_cell(self, r, c):
        self.dest_cell = (r, c)
        self.animating_dest = True
        self.pop_phase = 'growing'
        self.pop_scale = 1.0
        self.hovered_cell = None

    # --- Core Grassfire Logic ---
    def run_grassfire_algorithm(self):
        # 1. Forward Pass (BFS)
        queue = deque([self.start_cell])
        visited = {self.start_cell: 0}
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

        found = False
        while queue:
            curr_r, curr_c = queue.popleft()
            curr_dist = visited[(curr_r, curr_c)]

            if (curr_r, curr_c) == self.dest_cell:
                found = True
                break

            for dr, dc in directions:
                nr, nc = curr_r + dr, curr_c + dc
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    if (nr, nc) not in visited and (nr, nc) not in self.obstacle_cells:
                        visited[(nr, nc)] = curr_dist + 1
                        queue.append((nr, nc))

        self.bfs_map = visited
        self.max_distance = max(visited.values()) if visited else 0

        # 2. Find ALL Shortest Paths (Backtracking)
        self.all_shortest_paths = []
        self.path_colors = []  # Reset colors

        if found:
            self.find_all_paths(self.dest_cell, [self.dest_cell], visited)
            print(f"Found {len(self.all_shortest_paths)} unique shortest path(s).")

            # Generate random distinct colors for each path found
            for _ in range(len(self.all_shortest_paths)):
                # Generate RGB values between 50 and 255 to ensure visibility on dark bg
                r = random.randint(50, 255)
                g = random.randint(50, 255)
                b = random.randint(50, 255)
                self.path_colors.append((r, g, b))
        else:
            print("No Path Found!")

    def find_all_paths(self, current_node, current_path, visited_map):
        if current_node == self.start_cell:
            self.all_shortest_paths.append(current_path[::-1])
            return

        curr_r, curr_c = current_node
        curr_dist = visited_map.get(current_node)
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

        for dr, dc in directions:
            nr, nc = curr_r + dr, curr_c + dc
            if (nr, nc) in visited_map:
                if visited_map[(nr, nc)] == curr_dist - 1:
                    self.find_all_paths((nr, nc), current_path + [(nr, nc)], visited_map)

    # --- Animation Updaters ---

    def update_falling_animation(self):
        all_landed = True
        gravity = 0.5
        for r in range(self.rows):
            for c in range(self.cols):
                cell = self.cells[r][c]
                if not cell['landed']:
                    all_landed = False
                    cell['speed'] += gravity
                    cell['rect'].y += cell['speed']
                    if cell['rect'].y >= cell['target_y']:
                        cell['rect'].y = cell['target_y']
                        cell['speed'] = 0
                        cell['landed'] = True
        return all_landed

    def update_pop_animation(self, target_cells, color, target_type):
        speed = 0.05
        done = False
        if self.pop_phase == 'growing':
            self.pop_scale += speed
            if self.pop_scale >= 1.2: self.pop_phase = 'filling'
        elif self.pop_phase == 'filling':
            for r, c in target_cells:
                self.cells[r][c]['type'] = target_type
                self.cells[r][c]['color'] = color
            self.pop_phase = 'shrinking'
        elif self.pop_phase == 'shrinking':
            self.pop_scale -= speed
            if self.pop_scale <= 1.0:
                self.pop_scale = 1.0
                done = True
        return done

    def update_search_animation(self):
        grow_speed = 0.05
        if self.text_scale == 0.0:
            self.layer_cells = [pos for pos, dist in self.bfs_map.items() if dist == self.current_distance_layer]
            if not self.layer_cells:
                if self.current_distance_layer > self.max_distance: return True
                self.current_distance_layer += 1
                return False

        self.text_scale += grow_speed
        if self.text_scale >= 1.0:
            self.text_scale = 0.0
            self.current_distance_layer += 1
            if self.current_distance_layer > self.max_distance: return True
        return False

    def update_path_animation(self):
        if not self.all_shortest_paths: return True
        max_len = len(self.all_shortest_paths[0])

        if self.path_draw_index < max_len:
            self.path_draw_index += 1
            pygame.time.delay(50)
            return False
        return True

    # --- Draw ---

    def draw(self, surface, state):
        # 1. Draw Cells
        for r in range(self.rows):
            for c in range(self.cols):
                cell = self.cells[r][c]

                is_popping = False
                if self.animating_obstacles and (r, c) in self.obstacle_cells:
                    is_popping = True
                elif self.animating_start and (r, c) == self.start_cell:
                    is_popping = True
                elif self.animating_dest and (r, c) == self.dest_cell:
                    is_popping = True

                current_scale = self.pop_scale if is_popping else 1.0

                draw_width = self.cell_width * current_scale
                draw_height = self.cell_height * current_scale
                center_x = cell['target_x'] + self.cell_width / 2
                center_y = cell['rect'].y + self.cell_height / 2
                draw_rect = pygame.Rect(0, 0, draw_width, draw_height)
                draw_rect.center = (center_x, center_y)

                fill_color = cell['color']
                if self.hovered_cell == (r, c) and cell['type'] != 'obstacle':
                    if cell['type'] == 'empty' or state == 'MANUAL_OBSTACLE_SELECTION':
                        fill_color = HOVER_COLOR

                if cell['type'] != 'empty' or self.hovered_cell == (r, c):
                    pygame.draw.rect(surface, fill_color, draw_rect)
                else:
                    pygame.draw.rect(surface, DARK_BG, draw_rect)
                pygame.draw.rect(surface, WHITE, draw_rect, CELL_BORDER_WIDTH)

                # Numbers
                if state in ["ANIMATING_SEARCH", "DONE_ALL"]:
                    dist = self.bfs_map.get((r, c))
                    if dist is not None and (r, c) != self.start_cell:
                        font_scale = 1.0
                        if dist < self.current_distance_layer:
                            font_scale = 1.0
                        elif dist == self.current_distance_layer:
                            font_scale = self.text_scale
                        else:
                            font_scale = 0.0

                        if font_scale > 0:
                            text_surf = self.font.render(str(dist), True, TEXT_COLOR)
                            w = int(text_surf.get_width() * font_scale)
                            h = int(text_surf.get_height() * font_scale)
                            if w > 0 and h > 0:
                                scaled_text = pygame.transform.scale(text_surf, (w, h))
                                text_rect = scaled_text.get_rect(center=draw_rect.center)
                                surface.blit(scaled_text, text_rect)

        # 2. Draw ALL Shortest Paths
        if (state == "ANIMATING_PATH" or state == "DONE_ALL") and self.all_shortest_paths:
            for i, path in enumerate(self.all_shortest_paths):
                # Use stored random color for this specific path
                if i < len(self.path_colors):
                    color = self.path_colors[i]
                else:
                    color = (255, 255, 255)  # Fallback

                visible_length = min(self.path_draw_index + 1, len(path))
                points = []
                for k in range(visible_length):
                    r, c = path[k]
                    cx = self.cells[r][c]['target_x'] + self.cell_width / 2
                    cy = self.cells[r][c]['target_y'] + self.cell_height / 2
                    offset_x = (i % 3 - 1) * 3
                    offset_y = (i % 3 - 1) * 3
                    points.append((cx + offset_x, cy + offset_y))

                if len(points) > 1:
                    pygame.draw.lines(surface, color, False, points, 4)

        # 3. Visibility Overlay
        if self.visibility_mode == 'top_row':
            s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            s.fill((0, 0, 0, 200), (0, self.cell_height, SCREEN_WIDTH, SCREEN_HEIGHT))
            surface.blit(s, (0, 0))
        elif self.visibility_mode == 'bottom_right':
            s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            min_r = (self.rows // 2) + 1
            min_c = math.floor((2 * self.cols) / 3) + 1
            y_split = min_r * self.cell_height
            x_split = min_c * self.cell_width
            s.fill((0, 0, 0, 200), (0, 0, SCREEN_WIDTH, y_split))
            s.fill((0, 0, 0, 200), (0, y_split, x_split, SCREEN_HEIGHT - y_split))
            surface.blit(s, (0, 0))
        elif self.visibility_mode == 'dim_all':
            s = pygame.Surface((SCREEN_WIDTH, SCREEN_HEIGHT), pygame.SRCALPHA)
            s.fill((0, 0, 0, 180))
            surface.blit(s, (0, 0))