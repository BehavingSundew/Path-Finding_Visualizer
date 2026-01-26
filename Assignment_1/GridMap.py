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
    Draws a standard UI button. It features a "breathing" (pulsing alpha) outline
    in the idle state and turns solid black with a white border when hovered.

    :param screen: the main Pygame surface to draw on.
    :param rect: a pygame.Rect object defining the button's position and size.
    :param text: the string text to display inside the button.
    :param font: the pygame.font.Font object used to render the text.
    :param mouse_pos: a tuple (x, y) representing the current mouse cursor position.
    :param base_color: a tuple (r, g, b) for the base color (mostly overridden by black/white styles in current logic).
    :return: None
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
    """
    Draws a stationary text prompt with a semi-transparent dark background.
    Used for instructions that do not need to grab attention via animation.

    :param screen: the main Pygame surface to draw on.
    :param text: the string text to display inside the prompt.
    :param font: the pygame.Font object used to render the text.
    :param center_pos: a tuple (x, y) for the center coordinate of the prompt.
    :return: None
    """
    text_surf = font.render(text, True, WHITE)
    rect = text_surf.get_rect(center=center_pos)

    bg_rect = rect.inflate(20, 10)
    s = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
    s.fill((0, 0, 0, 150))
    screen.blit(s, bg_rect.topleft)

    screen.blit(text_surf, rect)


def draw_breathing_prompt(screen, text, font, center_pos):
    """
    Draws a text prompt that pulses in and out of visibility (alpha fading).
    Used to grab the user's attention for key steps (e.g., selecting Start/End nodes).

    :param screen: the main Pygame surface to draw on.
    :param text: the string text to display inside the prompt.
    :param font: the pygame.Font object used to render the text.
    :param center_pos: a tuple (x, y) for the center coordinate of the prompt.
    :return: None
    """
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
    """
    Draws the 'Restart' button in the top-right corner.
    The text is semi-transparent by default and becomes fully opaque on hover.

    :param screen: the main Pygame surface to draw on.
    :param rect: a pygame.Rect defining the clickable area.
    :param mouse_pos: a tuple (x, y) representing the current mouse cursor position.
    :param font: the pygame.Font object used to render the text.
    :return: None
    """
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
    Draws the Algorithm Selection Popup, including the modal background,
    the dropdown menu for selecting algorithms, and the 'Start' button.

    :param screen: the main Pygame surface to draw on.
    :param popup_rect: pygame.Rect for the main modal window.
    :param dropdown_rect: pygame.Rect for the dropdown selection box.
    :param start_btn_rect: pygame.Rect for the Start button.
    :param options: list of strings representing algorithm names (e.g., ["Grassfire"]).
    :param selected_idx: integer index of the currently selected option.
    :param is_open: boolean indicating if the dropdown menu is expanded.
    :param mouse_pos: a tuple (x, y) representing the current mouse cursor position.
    :param font: the pygame.Font object used to render the text.
    :return: None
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
    """
    The main controller class for the visualization.
    It manages the grid cells, animation states, obstacles, user selections,
    Grassfire algorithm execution, and pathfinding rendering.
    """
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
        """
        Initializes the grid structure. Each cell is a dictionary containing
        its Rect, physical properties (position, speed), type (empty/obstacle),
        and display properties (color, scale).
        """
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
        """
        Randomly selects a set of cells to become obstacles based on the input percentage.
        Initiates the obstacle 'pop' animation.

        :param percentage: float between 10-20 indicating obstacle density.
        :return: None
        """
        total_cells = self.rows * self.cols
        num_obstacles = math.ceil((percentage / 100) * total_cells)
        all_indices = [(r, c) for r in range(self.rows) for c in range(self.cols)]
        self.obstacle_cells = random.sample(all_indices, num_obstacles)
        self.animating_obstacles = True
        self.pop_phase = 'growing'
        self.pop_scale = 1.0

    def toggle_obstacle(self, r, c):
        """
        Manually switches a specific cell between 'obstacle' and 'empty' states.
        Used during Manual Obstacle Selection mode.

        :param r: row index
        :param c: column index
        :return: None
        """
        if (r, c) in self.obstacle_cells:
            self.obstacle_cells.remove((r, c))
            self.cells[r][c]['type'] = 'empty'
            self.cells[r][c]['color'] = DARK_BG
        else:
            self.obstacle_cells.append((r, c))
            self.cells[r][c]['type'] = 'obstacle'
            self.cells[r][c]['color'] = OBSTACLE_COLOR

    def get_cell_from_pos(self, x, y):
        """
        Converts screen pixel coordinates (mouse position) into grid indices (row, col).

        :param x: mouse x coordinate
        :param y: mouse y coordinate
        :return: tuple (row, col) if inside grid, else None.
        """
        c = x // self.cell_width
        r = y // self.cell_height
        if 0 <= r < self.rows and 0 <= c < self.cols:
            return r, c
        return None

    def is_valid_selection(self, r, c, mode):
        """
        Validates if a cell selection is allowed based on the current mode and assignment constraints.

        :param r: row index
        :param c: column index
        :param mode: string ('start', 'dest', or 'manual_obstacle').
        :return: boolean (True if selection is valid).
        """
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
        """
        Sets the Start Node coordinates and triggers its pop animation.

        :param r: row index
        :param c: column index
        :return: None
        """
        self.start_cell = (r, c)
        self.animating_start = True
        self.pop_phase = 'growing'
        self.pop_scale = 1.0
        self.hovered_cell = None

    def set_dest_cell(self, r, c):
        """
        Sets the Destination Node coordinates and triggers its pop animation.

        :param r: row index
        :param c: column index
        :return: None
        """
        self.dest_cell = (r, c)
        self.animating_dest = True
        self.pop_phase = 'growing'
        self.pop_scale = 1.0
        self.hovered_cell = None

    # --- Core Grassfire Logic ---
    def run_grassfire_algorithm(self):
        """
        Executes the Grassfire (Wavefront BFS) algorithm to calculate distances
        from the Start Node to all reachable cells. If a path exists, it then
        triggers the backtracking function to find all unique shortest paths.
        """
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
        """
        Recursive function to backtrack from Destination to Start, finding ALL possible shortest paths.

        :param current_node: tuple (r, c) of the current cell being checked.
        :param current_path: list of cells in the current path being built.
        :param visited_map: dictionary of {(r,c): distance} generated by BFS.
        :return: None (Results are appended to self.all_shortest_paths).
        """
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
        """
        Updates the physics for the initial 'falling boxes' animation.
        Applies gravity to cell y-positions until they hit their target.

        :return: boolean (True if all cells have landed, False otherwise).
        """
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
        """
        Handles the "Pop -> Change Color -> Shrink" animation for cells
        (used for Obstacles, Start Node, and Destination Node).

        :param target_cells: list of (r,c) tuples to animate.
        :param color: the target color to change the cells to.
        :param target_type: string type to set (e.g., 'obstacle', 'start').
        :return: boolean (True if animation sequence is complete).
        """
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
        """
        Animates the Grassfire expansion by making distance numbers
        "breath in" (scale up) layer by layer.

        :return: boolean (True if all layers have been animated).
        """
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
        """
        Incrementally draws the shortest path(s) line by line.

        :return: boolean (True if path drawing is complete).
        """
        if not self.all_shortest_paths: return True
        max_len = len(self.all_shortest_paths[0])

        if self.path_draw_index < max_len:
            self.path_draw_index += 1
            pygame.time.delay(50)
            return False
        return True

    # --- Draw ---

    def draw(self, surface, state):
        """
        Main render function. Draws the grid cells, applied colors/types,
        text numbers for distances, and the final shortest path lines.

        :param surface: the pygame surface to draw to.
        :param state: string representation of the current state of the grid (e.g., 'FALLING').
        :return: None
        """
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