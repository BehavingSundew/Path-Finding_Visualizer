from utils import *
from GridMap import *


# --- UI Helper ---
def draw_button(screen, rect, text, font, base_color=(50, 150, 255), text_color=WHITE):
    pygame.draw.rect(screen, base_color, rect, border_radius=15)
    pygame.draw.rect(screen, WHITE, rect, 2, border_radius=15)
    text_surf = font.render(text, True, text_color)
    text_rect = text_surf.get_rect(center=rect.center)
    screen.blit(text_surf, text_rect)


# --- Main Logic ---
def main():
    rows, cols = get_grid_dimensions()

    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Grassfire - All Shortest Paths")
    clock = pygame.time.Clock()

    grid = GridMap(rows, cols)
    state = "FALLING"

    # Define Buttons
    font_large = pygame.font.SysFont("Arial", 30)

    # "Algorithm Start" Button
    btn_algo = pygame.Rect(SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2 - 40, 300, 80)

    # "Mode Selection" Buttons
    btn_random = pygame.Rect(SCREEN_WIDTH // 2 - 220, SCREEN_HEIGHT // 2 - 40, 200, 80)
    btn_manual = pygame.Rect(SCREEN_WIDTH // 2 + 20, SCREEN_HEIGHT // 2 - 40, 200, 80)

    # "Done" Button (for manual mode) - Placed at bottom center
    btn_done = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 100, 200, 60)

    running = True
    while running:
        screen.fill(DARK_BG)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # --- Mouse Interaction ---
            # 1. Start/Dest Selection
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

            # 2. Manual Obstacle Selection
            elif state == "MANUAL_OBSTACLE_SELECTION":
                mouse_pos = pygame.mouse.get_pos()

                # Check for "Done" button click
                if event.type == pygame.MOUSEBUTTONDOWN and btn_done.collidepoint(event.pos):
                    # Proceed to next step
                    state = "SELECT_START_NODE"
                    grid.visibility_mode = 'top_row'
                else:
                    # Check for Grid Clicks
                    cell_pos = grid.get_cell_from_pos(*mouse_pos)
                    if cell_pos:
                        grid.hovered_cell = cell_pos
                        if event.type == pygame.MOUSEBUTTONDOWN:
                            # Toggle obstacle
                            grid.toggle_obstacle(*cell_pos)
                    else:
                        grid.hovered_cell = None

            # 3. Mode Selection (Random vs Manual)
            elif state == "SELECT_OBSTACLE_MODE":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if btn_random.collidepoint(event.pos):
                        grid.visibility_mode = 'all'
                        state = "INPUT_OBSTACLES"  # Go to random % input
                    elif btn_manual.collidepoint(event.pos):
                        grid.visibility_mode = 'all'
                        state = "MANUAL_OBSTACLE_SELECTION"

            # 4. Algorithm Start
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
                # Instead of going straight to input, go to mode selection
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

        elif state == "SELECT_ALGORITHM":
            draw_button(screen, btn_algo, "Start Grassfire", font_large)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()