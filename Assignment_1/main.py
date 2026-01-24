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

    btn_rect = pygame.Rect(SCREEN_WIDTH // 2 - 150, SCREEN_HEIGHT // 2 - 40, 300, 80)
    btn_font = pygame.font.SysFont("Arial", 30)

    running = True
    while running:
        screen.fill(DARK_BG)

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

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

            elif state == "SELECT_ALGORITHM":
                if event.type == pygame.MOUSEBUTTONDOWN:
                    if btn_rect.collidepoint(event.pos):
                        grid.visibility_mode = 'all'
                        grid.run_grassfire_algorithm()
                        state = "ANIMATING_SEARCH"

        if state == "FALLING":
            if grid.update_falling_animation():
                pygame.time.delay(500)
                state = "INPUT_OBSTACLES"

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

        grid.draw(screen, state)

        if state == "SELECT_ALGORITHM":
            pygame.draw.rect(screen, (50, 150, 255), btn_rect, border_radius=15)
            pygame.draw.rect(screen, WHITE, btn_rect, 2, border_radius=15)
            text_surf = btn_font.render("Start Grassfire", True, WHITE)
            text_rect = text_surf.get_rect(center=btn_rect.center)
            screen.blit(text_surf, text_rect)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()