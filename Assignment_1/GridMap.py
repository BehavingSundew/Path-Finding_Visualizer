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

# List of bright neon colors for multiple paths
PATH_COLORS = [
    (255, 255, 0),  # Yellow
    (0, 255, 255),  # Cyan
    (255, 0, 255),  # Magenta
    (255, 165, 0),  # Orange
    (50, 205, 50),  # Lime
    (138, 43, 226),  # Blue Violet
    (255, 20, 147)  # Deep Pink
]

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

    def get_cell_from_pos(self, x, y):
        c = x // self.cell_width
        r = y // self.cell_height
        if 0 <= r < self.rows and 0 <= c < self.cols:
            return (r, c)
        return None

    def is_valid_selection(self, r, c, mode):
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
                break  # Optimization: Stop once dest is hit (optional for just one path, but we need full map for all paths?)
                # Actually, for "all shortest paths", standard BFS is fine because once we hit dest at depth D,
                # we don't need D+1. But we must ensure we processed all nodes at depth D-1.
                # Standard BFS queue order guarantees this.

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
        if found:
            # We use a recursive function to find all parents
            self.find_all_paths(self.dest_cell, [self.dest_cell], visited)
            print(f"Found {len(self.all_shortest_paths)} unique shortest paths.")
        else:
            print("No Path Found!")

    def find_all_paths(self, current_node, current_path, visited_map):
        # Base Case: Reached Start
        if current_node == self.start_cell:
            # Add a copy of the reversed path
            self.all_shortest_paths.append(current_path[::-1])
            return

        curr_r, curr_c = current_node
        curr_dist = visited_map.get(current_node)

        # Look for neighbors with dist = curr_dist - 1
        directions = [(-1, 0), (1, 0), (0, -1), (0, 1)]

        for dr, dc in directions:
            nr, nc = curr_r + dr, curr_c + dc
            if (nr, nc) in visited_map:
                if visited_map[(nr, nc)] == curr_dist - 1:
                    # Recursive Step
                    # We pass a new list to avoid reference issues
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
        # Find the maximum length among all paths
        if not self.all_shortest_paths: return True
        max_len = len(self.all_shortest_paths[0])  # All shortest paths have same length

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
                if self.hovered_cell == (r, c) and cell['type'] == 'empty':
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

            # To make lines visible when they overlap, we can use slightly different offsets or widths
            # But simpler is to just draw them all. Last drawn is on top.
            # Using random colors for each path.

            for i, path in enumerate(self.all_shortest_paths):
                # Pick a color based on index
                color = PATH_COLORS[i % len(PATH_COLORS)]

                # Get points up to current animation index
                visible_length = min(self.path_draw_index + 1, len(path))
                points = []
                for k in range(visible_length):
                    r, c = path[k]
                    cx = self.cells[r][c]['target_x'] + self.cell_width / 2
                    cy = self.cells[r][c]['target_y'] + self.cell_height / 2

                    # Offset slightly based on path index to prevent total overlap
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