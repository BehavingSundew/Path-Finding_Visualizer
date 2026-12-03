from utils import *
from GridMap import *

# --- Main Logic ---
def main():
    rows, cols = get_grid_dimensions()

    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Grassfire - All Shortest Paths")
    clock = pygame.time.Clock()

    grid = GridMap(rows, cols)
    state = "FALLING"

    # Define Fonts & Buttons
    font_large = pygame.font.SysFont("Arial", 30)
    font_prompt = pygame.font.SysFont("Arial", 40, bold=True)
    font_small = pygame.font.SysFont("Arial", 20)

    # Mode Buttons
    btn_random = pygame.Rect(SCREEN_WIDTH // 2 - 220, SCREEN_HEIGHT // 2 - 40, 200, 80)
    btn_manual = pygame.Rect(SCREEN_WIDTH // 2 + 20, SCREEN_HEIGHT // 2 - 40, 200, 80)
    btn_done = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 100, 200, 60)

    redo_btn_rect = pygame.Rect(SCREEN_WIDTH - 120, 10, 110, 30)

    # Popup State Variables
    popup_rect = pygame.Rect(SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 - 150, 400, 300)
    dropdown_rect = pygame.Rect(popup_rect.centerx - 150, popup_rect.top + 100, 300, 50)
    start_btn_rect = pygame.Rect(popup_rect.centerx - 100, popup_rect.bottom - 80, 200, 50)
    algo_options = ["Grassfire", "Dijkstra (Future)"]
    selected_algo_idx = 0
    dropdown_open = False

    running = True
    while running:
        screen.fill(DARK_BG)
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # --- CHECK RESTART CLICK (Only if DONE_ALL) ---
            if state == "DONE_ALL":
                if event.type == pygame.MOUSEBUTTONDOWN and redo_btn_rect.collidepoint(event.pos):
                    # 1. Get new dimensions
                    rows, cols = get_grid_dimensions()
                    # 2. Re-initialize
                    grid = GridMap(rows, cols)
                    # 3. Reset States
                    state = "FALLING"
                    dropdown_open = False
                    selected_algo_idx = 0
                    continue

                    # --- State-Specific Mouse Interaction ---
            if state in ["SELECT_START_NODE", "SELECT_DEST_NODE"]:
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
                    if dropdown_open:
                        option_height = dropdown_rect.height
                        for i in range(len(algo_options)):
                            opt_rect = pygame.Rect(dropdown_rect.left, dropdown_rect.bottom + i * option_height,
                                                   dropdown_rect.width, option_height)
                            if opt_rect.collidepoint(event.pos):
                                selected_algo_idx = i
                                dropdown_open = False
                                break
                        if not dropdown_rect.collidepoint(event.pos):
                            dropdown_open = False
                    else:
                        if dropdown_rect.collidepoint(event.pos):
                            dropdown_open = not dropdown_open
                        elif start_btn_rect.collidepoint(event.pos):
                            selected_algo = algo_options[selected_algo_idx]
                            grid.visibility_mode = 'all'
                            if selected_algo == "Grassfire":
                                grid.run_grassfire_algorithm()
                                state = "ANIMATING_SEARCH"
                            else:
                                print(f"{selected_algo} not implemented yet.")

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

        if state == "SELECT_OBSTACLE_MODE":
            draw_static_prompt(screen, "Choose Obstacle Mode", font_prompt,
                               (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2 - 150))
            draw_button(screen, btn_random, "Random", font_large, mouse_pos)
            draw_button(screen, btn_manual, "Manual", font_large, mouse_pos)

        elif state == "MANUAL_OBSTACLE_SELECTION":
            draw_button(screen, btn_done, "Done", font_large, mouse_pos, base_color=(50, 200, 50))

        elif state == "SELECT_START_NODE":
            draw_breathing_prompt(screen, "Select Start Node", font_prompt, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))

        elif state == "SELECT_DEST_NODE":
            draw_breathing_prompt(screen, "Select Destination", font_prompt, (SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2))

        elif state == "SELECT_ALGORITHM":
            draw_popup(screen, popup_rect, dropdown_rect, start_btn_rect, algo_options, selected_algo_idx,
                       dropdown_open, mouse_pos, font_large)

        # Only draw Restart button at the end
        if state == "DONE_ALL":
            draw_redo_button(screen, redo_btn_rect, mouse_pos, font_small)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()