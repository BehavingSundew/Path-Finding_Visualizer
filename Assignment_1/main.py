import math
from utils import *
from GridMap import *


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


# --- Main Logic ---
def main():
    rows, cols = get_grid_dimensions()

    pygame.init()
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption("Grid Map - All Shortest Paths")
    clock = pygame.time.Clock()

    grid = GridMap(rows, cols)
    state = "FALLING"

    # Define Fonts & Buttons
    font_large = pygame.font.SysFont("Arial", 30)
    font_prompt = pygame.font.SysFont("Arial", 40, bold=True)

    # Mode Buttons
    btn_random = pygame.Rect(SCREEN_WIDTH // 2 - 220, SCREEN_HEIGHT // 2 - 40, 200, 80)
    btn_manual = pygame.Rect(SCREEN_WIDTH // 2 + 20, SCREEN_HEIGHT // 2 - 40, 200, 80)
    btn_done = pygame.Rect(SCREEN_WIDTH // 2 - 100, SCREEN_HEIGHT - 100, 200, 60)

    # Popup State Variables
    popup_rect = pygame.Rect(SCREEN_WIDTH // 2 - 200, SCREEN_HEIGHT // 2 - 150, 400, 300)
    dropdown_rect = pygame.Rect(popup_rect.centerx - 150, popup_rect.top + 100, 300, 50)
    start_btn_rect = pygame.Rect(popup_rect.centerx - 100, popup_rect.bottom - 80, 200, 50)

    algo_options = ["Grassfire", "Dijkstra (Future)"]  # Add more here
    selected_algo_idx = 0
    dropdown_open = False

    running = True
    while running:
        screen.fill(DARK_BG)
        mouse_pos = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            # --- Mouse Interaction ---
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
                        # Check clicks on options
                        option_height = dropdown_rect.height
                        for i in range(len(algo_options)):
                            opt_rect = pygame.Rect(dropdown_rect.left, dropdown_rect.bottom + i * option_height,
                                                   dropdown_rect.width, option_height)
                            if opt_rect.collidepoint(event.pos):
                                selected_algo_idx = i
                                dropdown_open = False
                                break
                        # Click outside to close
                        if not dropdown_rect.collidepoint(event.pos):
                            dropdown_open = False

                    else:
                        # Open Dropdown
                        if dropdown_rect.collidepoint(event.pos):
                            dropdown_open = not dropdown_open

                        # Start Button
                        elif start_btn_rect.collidepoint(event.pos):
                            # Execute selected algorithm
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
            # Draw the new Popup instead of the single button
            draw_popup(screen, popup_rect, dropdown_rect, start_btn_rect, algo_options, selected_algo_idx,
                       dropdown_open, mouse_pos, font_large)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()