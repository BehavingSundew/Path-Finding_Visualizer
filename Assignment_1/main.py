import math
from utils import *
from GridMap import *


# --- UI Helper ---
def draw_button(screen, rect, text, font, base_color=(50, 150, 255), text_color=WHITE):
    pygame.draw.rect(screen, base_color, rect, border_radius=15)
    pygame.draw.rect(screen, WHITE, rect, 2, border_radius=15)
    text_surf = font.render(text, True, text_color)
    text_rect = text_surf.get_rect(center=rect.center)
    screen.blit(text_surf, text_rect)


def draw_breathing_prompt(screen, text, font, center_pos):
    """Draws text that pulses in and out of visibility."""
    # Create a surface for the text that supports alpha
    text_surf = font.render(text, True, WHITE)
    alpha_surf = pygame.Surface(text_surf.get_size(), pygame.SRCALPHA)

    # Calculate alpha using sine wave: range 50 to 255
    # time.get_ticks() gives milliseconds. Divide by 500 for speed.
    time = pygame.time.get_ticks()
    alpha = int(152.5 + 102.5 * math.sin(time / 300.0))  # Oscillates between ~50 and 255

    # Apply alpha
    alpha_surf.fill((255, 255, 255, alpha))
    text_surf.blit(alpha_surf, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)

    # Draw centered
    rect = text_surf.get_rect(center=center_pos)

    # Draw a slight dark background behind text for better contrast
    bg_rect = rect.inflate(20, 10)
    s = pygame.Surface((bg_rect.width, bg_rect.height), pygame.SRCALPHA)
    s.fill((0, 0, 0, 150))  # Semi-transparent black box
    screen.blit(s, bg_rect.topleft)

    screen.blit(text_surf, rect)


# --- Main Logic ---
def main():
    rows, cols = get_grid_dimensions()

    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Grassfire - All Shortest Paths")
    clock = pygame.time.Clock()

    grid = GridMap(rows, cols)
    state = "FALLING"

    # Define Buttons & Fonts
    font_large = pygame.font.SysFont("Arial", 30)
    font_prompt = pygame.font.SysFont("Arial", 40, bold=True)

    # Buttons
    btn_algo = pygame.Rect(SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2 - 40, 300, 80)
    btn_random = pygame.Rect(SCREEN_WIDTH // 2 - 220, SCREEN_HEIGHT // 2 - 40, 200, 80)
    btn_manual = pygame.Rect(SCREEN_WIDTH // 2 + 20, SCREEN_HEIGHT // 2 - 40, 200, 80)
    btn_done = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 100, 200, 60)

    running = True
    while running:
        screen.fill(DARK_BG)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # --- Mouse Interaction ---
            if state in ["SELECT_START_NODE", "SELECT_DEST_NODE"]:
                mouse_pos = pygame.mouse.get_pos()
                cell_pos = grid.get_cell_from_pos(*mouse_pos)
                mode = 'start' if state == "SELECT_START_NODE" else 'dest'

                if cell_pos and grid.is_valid_selection(cell_pos[0], cell_pos[1], mode):
                    grid.hovered_cell = cell_pos
                    if event.type == pygame.MOUSEBUTTONDOWN:
                        grid.visibility_mode = 'all'
                        if mode == 'start':
                            grid.set_start_cell(*cell_pos)
                            state = "ANIMATING_START"
                        else:
                            grid.set_dest_cell(*cell_pos)
                            state = "ANIMATING_DEST"
                else:
                    grid.hovered_cell = None

            elif state == "MANUAL_OBSTACLE_SELECTION":
                mouse_pos = pygame.mouse.get_pos()
                if event.type == pygame.MOUSEBUTTONDOWN and btn_done.collidepoint(event.pos):
                    state = "SELECT_START_NODE"
                    grid.visibility_mode = 'top_row'
                else:
                    cell_pos = grid.get_cell_from_pos(*mouse_pos)
                    if cell_pos:
                        grid.hovered_cell = cell_pos
                        if event.type == pygame.MOUSEBUTTONDOWN:
                            grid.toggle_obstacle(*cell_pos)
                    else:
                        grid.hovered_cell = None

            elif state == "SELECT_OBSTACLE_MODE":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if btn_random.collidepoint(event.pos):
                        grid.visibility_mode = 'all'
                        state = "INPUT_OBSTACLES"
                    elif btn_manual.collidepoint(event.pos):
                        grid.visibility_mode = 'all'
                        state = "MANUAL_OBSTACLE_SELECTION"

            elif state == "SELECT_ALGORITHM":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if btn_algo.collidepoint(event.pos):
                        grid.visibility_mode = 'all'
                        grid.run_grassfire_algorithm()
                        state = "ANIMATING_SEARCH"

        # --- State Machine Updates ---
        if state == "FALLING":
            if grid.update_falling_animation():
                pygame.time.delay(500)
                state = "SELECT_OBSTACLE_MODE"
                grid.visibility_mode = 'dim_all'

        elif state == "INPUT_OBSTACLES":
            grid.draw(screen, state)
            pygame.display.flip()
            pct = get_obstacle_percentage()
            if pct:
                grid.generate_obstacles(pct)
                state = "ANIMATING_OBSTACLES"
            else:
                running = False

        elif state == "ANIMATING_OBSTACLES":
            if grid.update_pop_animation(grid.obstacle_cells, OBSTACLE_COLOR, 'obstacle'):
                grid.animating_obstacles = False
                state = "SELECT_START_NODE"
                grid.visibility_mode = 'top_row'

        elif state == "ANIMATING_START":
            if grid.update_pop_animation([grid.start_cell], START_COLOR, 'start'):
                grid.animating_start = False
                state = "SELECT_DEST_NODE"
                grid.visibility_mode = 'bottom_right'

        elif state == "ANIMATING_DEST":
            if grid.update_pop_animation([grid.dest_cell], DEST_COLOR, 'dest'):
                grid.animating_dest = False
                state = "SELECT_ALGORITHM"
                grid.visibility_mode = 'dim_all'

        elif state == "ANIMATING_SEARCH":
            if grid.update_search_animation():
                state = "ANIMATING_PATH"

        elif state == "ANIMATING_PATH":
            if grid.update_path_animation():
                state = "DONE_ALL"

        # --- Drawing ---
        grid.draw(screen, state)

        # Draw UI based on state
        if state == "SELECT_OBSTACLE_MODE":
            draw_button(screen, btn_random, "Random", font_large)
            draw_button(screen, btn_manual, "Manual", font_large)

        elif state == "MANUAL_OBSTACLE_SELECTION":
            draw_button(screen, btn_done, "Done", font_large, base_color=(50, 200, 50))

        elif state == "SELECT_START_NODE":
            # Prompt for Start Node
            draw_breathing_prompt(screen, "Select Start Node", font_prompt, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))

        elif state == "SELECT_DEST_NODE":
            # Prompt for Destination Node
            draw_breathing_prompt(screen, "Select Destination", font_prompt, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))

        elif state == "SELECT_ALGORITHM":
            draw_button(screen, btn_algo, "Start Grassfire", font_large)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()