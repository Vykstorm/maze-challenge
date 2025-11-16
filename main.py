import argparse
import random
import sys
from typing import Optional
from mover import mover
import pygame


# ============================================================
# USER AI CONTROL FUNCTION – YOU IMPLEMENT THIS
# ============================================================

def control(x: int,
            y: int,
            up: bool,
            left: bool,
            right: bool,
            down: bool,
            target_x: int,
            target_y: int) -> int:
    """
    Decide the next move for the robot.

    Parameters
    ----------
    x, y : int
        Current player cell coordinates.
    up, left, right, down : bool
        Whether there is a WALL in that direction.
        True  => there IS a wall, you CANNOT move there.
        False => there is NO wall, you CAN move there.
    target_x, target_y : int
        Coordinates of the goal cell.

    Returns
    -------
    int
        Direction code:
            1 = UP
            2 = LEFT
            3 = RIGHT
            4 = DOWN
        Any other value = do not move.

    NOTE:
        This default implementation is just a stub.
        Replace it with your own algorithm (BFS, DFS, A*, etc.).
    """
    return mover(
        x, y, up, left, right, down, target_x, target_y
    )


# ============================================================
# MAZE GENERATION
# ============================================================

def generate_maze(width: int, height: int, complexity: float) -> list:
    """
    Generate a maze using randomized DFS, then add some loops
    depending on 'complexity' in [0.0, 1.0].

    Cells:
        0 = empty/passable
        1 = wall
    """
    width = max(5, width)
    height = max(5, height)
    complexity = max(0.0, min(1.0, complexity))

    maze = [[1 for _ in range(width)] for _ in range(height)]

    start = (0, 0)
    stack = [start]
    maze[0][0] = 0

    # DFS to create a perfect maze (no loops)
    while stack:
        x, y = stack[-1]
        neighbors = []
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height and maze[ny][nx] == 1:
                # Avoid creating too many open neighbors
                open_neighbors = 0
                for ddx, ddy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
                    sx, sy = nx + ddx, ny + ddy
                    if 0 <= sx < width and 0 <= sy < height:
                        if maze[sy][sx] == 0:
                            open_neighbors += 1
                if open_neighbors <= 1:
                    neighbors.append((nx, ny))
        if neighbors:
            nx, ny = random.choice(neighbors)
            maze[ny][nx] = 0
            stack.append((nx, ny))
        else:
            stack.pop()

    # Ensure end cell is open
    maze[height - 1][width - 1] = 0

    # Add loops: remove random walls depending on complexity
    wall_cells = [(x, y) for y in range(height) for x in range(width)
                  if maze[y][x] == 1]

    extra_openings = int(len(wall_cells) * complexity * 0.25)
    random.shuffle(wall_cells)

    for i in range(extra_openings):
        if i >= len(wall_cells):
            break
        x, y = wall_cells[i]
        open_neighbors = 0
        for dx, dy in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nx, ny = x + dx, y + dy
            if 0 <= nx < width and 0 <= ny < height:
                if maze[ny][nx] == 0:
                    open_neighbors += 1
        if open_neighbors >= 1:
            maze[y][x] = 0

    return maze


# ============================================================
# SPRITESHEET CREATION (PIXEL ART)
# ============================================================

TILE_SIZE = 32
MOVE_DELAY_MS = 150  # time between AI moves in ms


def create_spritesheet(tile_size: int) -> pygame.Surface:
    """
    Create a tiny pixel-art spritesheet with three tiles in a row:
    [0] wall, [1] floor, [2] rumba robot.
    """
    sheet_width = tile_size * 3
    sheet_height = tile_size
    sheet = pygame.Surface((sheet_width, sheet_height), pygame.SRCALPHA)

    # --- WALL TILE (index 0) ---
    wall_rect = pygame.Rect(0, 0, tile_size, tile_size)
    sheet.fill((70, 70, 90), wall_rect)  # base color

    # Brick pattern
    for y in range(0, tile_size, 4):
        pygame.draw.line(sheet, (90, 90, 120),
                         (wall_rect.left, wall_rect.top + y),
                         (wall_rect.right, wall_rect.top + y), 1)
    for x in range(0, tile_size, 8):
        pygame.draw.line(sheet, (90, 90, 120),
                         (wall_rect.left + x, wall_rect.top),
                         (wall_rect.left + x, wall_rect.bottom), 1)

    # --- FLOOR TILE (index 1) ---
    floor_rect = pygame.Rect(tile_size, 0, tile_size, tile_size)
    sheet.fill((25, 25, 25), floor_rect)
    # Speckle pattern for texture
    for _ in range(tile_size * 4):
        px = random.randint(floor_rect.left, floor_rect.right - 1)
        py = random.randint(floor_rect.top, floor_rect.bottom - 1)
        shade = random.randint(30, 60)
        sheet.set_at((px, py), (shade, shade, shade))

    # --- RUMBA ROBOT TILE (index 2) ---
    robot_rect = pygame.Rect(tile_size * 2, 0, tile_size, tile_size)
    sheet.fill((0, 0, 0, 0), robot_rect)  # transparent

    cx = robot_rect.left + tile_size // 2
    cy = robot_rect.top + tile_size // 2
    radius = tile_size // 3

    # Body
    pygame.draw.circle(sheet, (180, 180, 210), (cx, cy), radius)
    pygame.draw.circle(sheet, (80, 80, 100), (cx, cy), radius, 2)

    # "Sensor" bar on top
    bar_width = tile_size // 2
    bar_height = tile_size // 6
    bar_rect = pygame.Rect(
        cx - bar_width // 2,
        cy - radius - bar_height // 2,
        bar_width,
        bar_height
    )
    pygame.draw.rect(sheet, (200, 200, 230), bar_rect)
    pygame.draw.rect(sheet, (60, 60, 80), bar_rect, 1)

    # Eyes
    eye_offset = radius // 2
    pygame.draw.circle(sheet, (40, 220, 255), (cx - eye_offset, cy - 2), 2)
    pygame.draw.circle(sheet, (40, 220, 255), (cx + eye_offset, cy - 2), 2)

    # Wheels/shadow
    wheel_rect = pygame.Rect(
        robot_rect.left + 4,
        robot_rect.bottom - 4,
        tile_size - 8,
        3
    )
    pygame.draw.rect(sheet, (40, 40, 40), wheel_rect)

    return sheet


# ============================================================
# GAME LOGIC
# ============================================================

def draw_maze(screen: pygame.Surface,
              maze: list,
              spritesheet: pygame.Surface,
              player_pos: tuple,
              target_pos: tuple):
    height = len(maze)
    width = len(maze[0])

    wall_src = pygame.Rect(0, 0, TILE_SIZE, TILE_SIZE)
    floor_src = pygame.Rect(TILE_SIZE, 0, TILE_SIZE, TILE_SIZE)
    robot_src = pygame.Rect(TILE_SIZE * 2, 0, TILE_SIZE, TILE_SIZE)

    # Draw tiles
    for y in range(height):
        for x in range(width):
            dst = pygame.Rect(x * TILE_SIZE, y * TILE_SIZE,
                              TILE_SIZE, TILE_SIZE)
            if maze[y][x] == 1:
                src = wall_src
            else:
                src = floor_src
            screen.blit(spritesheet, dst, src)

    # Draw goal (highlighted clearly)
    tx, ty = target_pos
    goal_rect = pygame.Rect(tx * TILE_SIZE, ty * TILE_SIZE,
                            TILE_SIZE, TILE_SIZE)

    # Slightly brighter floor base under highlight (in case of any mismatch)
    screen.blit(spritesheet, goal_rect, floor_src)

    # Translucent green overlay
    overlay = pygame.Surface((TILE_SIZE, TILE_SIZE), pygame.SRCALPHA)
    overlay.fill((0, 255, 100, 120))  # RGBA (with alpha)
    screen.blit(overlay, goal_rect.topleft)

    # Draw player on top
    px, py = player_pos
    dst = pygame.Rect(px * TILE_SIZE, py * TILE_SIZE, TILE_SIZE, TILE_SIZE)
    screen.blit(spritesheet, dst, robot_src)


def is_wall(maze: list, x: int, y: int) -> bool:
    h = len(maze)
    w = len(maze[0])
    if x < 0 or y < 0 or x >= w or y >= h:
        return True
    return maze[y][x] == 1


def run_game(screen: pygame.Surface,
             spritesheet: pygame.Surface,
             maze: list,
             max_moves: int) -> bool:
    """
    Single maze game.
    max_moves = maximum number of moves allowed to reach the goal.

    Returns True if goal reached within max_moves, False otherwise.
    """
    clock = pygame.time.Clock()
    height = len(maze)
    width = len(maze[0])

    player_x, player_y = 0, 0
    target_x, target_y = width - 1, height - 1

    steps = 0
    time_since_move = 0
    running = True
    success = False

    font = pygame.font.SysFont("consolas", 18)

    while running:
        dt = clock.tick(60)
        time_since_move += dt

        # Handle quit events
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit(0)

        # AI move
        if time_since_move >= MOVE_DELAY_MS and steps < max_moves:
            time_since_move = 0

            up_wall = is_wall(maze, player_x, player_y - 1)
            left_wall = is_wall(maze, player_x - 1, player_y)
            right_wall = is_wall(maze, player_x + 1, player_y)
            down_wall = is_wall(maze, player_x, player_y + 1)

            direction = control(
                player_x, player_y,
                up_wall, left_wall, right_wall, down_wall,
                target_x, target_y
            )

            new_x, new_y = player_x, player_y
            if direction == 1 and not up_wall:
                new_y -= 1
            elif direction == 2 and not left_wall:
                new_x -= 1
            elif direction == 3 and not right_wall:
                new_x += 1
            elif direction == 4 and not down_wall:
                new_y += 1

            if not is_wall(maze, new_x, new_y):
                player_x, player_y = new_x, new_y

            steps += 1

            if player_x == target_x and player_y == target_y:
                success = True
                running = False

        # If we used up all moves and haven't reached goal, stop.
        if steps >= max_moves and not success:
            running = False

        # Rendering
        screen.fill((0, 0, 0))
        draw_maze(screen, maze, spritesheet, (player_x, player_y),
                  (target_x, target_y))

        text = f"Moves: {steps}/{max_moves}"
        hud_surf = font.render(text, True, (255, 255, 255))
        screen.blit(hud_surf, (10, 10))

        pygame.display.flip()

    return success


# ============================================================
# MAIN / CLI
# ============================================================

def parse_args(argv: Optional[list] = None):
    parser = argparse.ArgumentParser(
        description="2D Maze Game with AI-controlled Rumba Robot (Pygame)"
    )
    parser.add_argument("--width", type=int, default=20,
                        help="Maze width in cells (default: 20)")
    parser.add_argument("--height", type=int, default=15,
                        help="Maze height in cells (default: 15)")
    parser.add_argument("--complexity", type=float, default=0.7,
                        help="Maze complexity in [0.0, 1.0] (default: 0.7)")
    parser.add_argument("--rounds", type=int, default=200,
                        help="Maximum number of MOVES allowed in a single game "
                             "(default: 200)")

    return parser.parse_args(argv)


def main(argv: Optional[list] = None):
    args = parse_args(argv)

    pygame.init()
    pygame.display.set_caption("AI Rumba Maze")

    maze_width = max(5, args.width)
    maze_height = max(5, args.height)
    complexity = max(0.0, min(1.0, args.complexity))

    # Here: 'rounds' is the MAXIMUM NUMBER OF MOVES
    max_moves = max(1, args.rounds)

    screen_width = maze_width * TILE_SIZE
    screen_height = maze_height * TILE_SIZE
    screen = pygame.display.set_mode((screen_width, screen_height))

    spritesheet = create_spritesheet(TILE_SIZE)
    maze = generate_maze(maze_width, maze_height, complexity)

    success = run_game(screen, spritesheet, maze, max_moves)

    if success:
        print(f"Solved the maze in <= {max_moves} moves!")
    else:
        print(f"Failed to solve the maze within {max_moves} moves.")

    pygame.quit()


if __name__ == "__main__":
    main()
