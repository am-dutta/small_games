import pygame
import random
import sys

# ────────────────────────────────────────────────
# SETTINGS
# ────────────────────────────────────────────────
WIDTH, HEIGHT = 300, 600
SIDE_PANEL = 200
WIN_WIDTH = WIDTH + SIDE_PANEL
BLOCK_SIZE = 30
COLS = WIDTH // BLOCK_SIZE  # 10
ROWS = HEIGHT // BLOCK_SIZE  # 20

BLACK = (0, 0, 0)
WHITE = (220, 220, 220)
GRAY = (50, 50, 50)
BG = (18, 18, 25)

COLORS = [
    (0, 255, 255),    # I
    (255, 255, 0),    # O
    (147, 112, 219),  # T
    (50, 205, 50),    # S
    (220, 20, 60),    # Z
    (30, 144, 255),   # J
    (255, 140, 0)     # L
]

SHAPES = [
    [[1, 1, 1, 1]],               # I
    [[1, 1], [1, 1]],             # O
    [[0, 1, 0], [1, 1, 1]],       # T
    [[0, 1, 1], [1, 1, 0]],       # S
    [[1, 1, 0], [0, 1, 1]],       # Z
    [[1, 0, 0], [1, 1, 1]],       # J
    [[0, 0, 1], [1, 1, 1]]        # L
]

class Piece:
    def __init__(self, x, y, shape_idx):
        self.x = x
        self.y = y
        self.shape_idx = shape_idx
        self.shape = SHAPES[shape_idx]
        self.color = COLORS[shape_idx]
        self.rotation = 0

    def rotate(self):
        self.rotation = (self.rotation + 1) % 4

    def get_shape(self):
        shape = self.shape
        for _ in range(self.rotation):
            shape = [list(row) for row in zip(*shape[::-1])]
        return shape

def convert_shape_format(piece):
    shape = piece.get_shape()
    positions = []
    offset_x = -len(shape[0]) // 2
    offset_y = -len(shape) // 2 + 1
    for y, row in enumerate(shape):
        for x, cell in enumerate(row):
            if cell == 1:
                positions.append((piece.x + x + offset_x, piece.y + y + offset_y))
    return positions

def valid_space(piece, locked):
    formatted = convert_shape_format(piece)
    for x, y in formatted:
        if y < 0:
            continue
        if x < 0 or x >= COLS or y >= ROWS:
            return False
        if (x, y) in locked:
            return False
    return True

def create_grid(locked):
    grid = [[BLACK for _ in range(COLS)] for _ in range(ROWS)]
    for (x, y), color in locked.items():
        if 0 <= x < COLS and 0 <= y < ROWS:
            grid[y][x] = color
    return grid

def draw_grid(surface, grid):
    for y in range(ROWS):
        for x in range(COLS):
            pygame.draw.rect(surface, grid[y][x],
                             (x * BLOCK_SIZE, y * BLOCK_SIZE, BLOCK_SIZE, BLOCK_SIZE))
    for i in range(ROWS + 1):
        pygame.draw.line(surface, GRAY, (0, i * BLOCK_SIZE), (WIDTH, i * BLOCK_SIZE))
    for j in range(COLS + 1):
        pygame.draw.line(surface, GRAY, (j * BLOCK_SIZE, 0), (j * BLOCK_SIZE, HEIGHT))

def draw_side_panel(surface, score, next_piece):
    pygame.draw.rect(surface, (30, 30, 40), (WIDTH, 0, SIDE_PANEL, HEIGHT))
    
    font = pygame.font.SysFont("consolas", 36, bold=True)
    text = font.render("Score", True, WHITE)
    surface.blit(text, (WIDTH + 30, 40))
    score_text = font.render(f"{score:,}", True, (100, 255, 180))
    surface.blit(score_text, (WIDTH + 30, 90))

    font_next = pygame.font.SysFont("consolas", 28, bold=True)
    next_label = font_next.render("Next", True, WHITE)
    surface.blit(next_label, (WIDTH + 55, 180))

    shape = next_piece.get_shape()
    nx = WIDTH + 70
    ny = 240
    bs = BLOCK_SIZE - 4
    for y, row in enumerate(shape):
        for x, cell in enumerate(row):
            if cell == 1:
                pygame.draw.rect(surface, next_piece.color,
                                 (nx + x * bs, ny + y * bs, bs, bs))
                pygame.draw.rect(surface, GRAY,
                                 (nx + x * bs, ny + y * bs, bs, bs), 1)

def clear_rows(locked):
    full_rows = []
    for y in range(ROWS):
        if all((x, y) in locked for x in range(COLS)):
            full_rows.append(y)
    if not full_rows:
        return 0

    num_cleared = len(full_rows)

    for y in full_rows:
        for x in range(COLS):
            locked.pop((x, y), None)

    full_rows.sort()
    new_locked = {}
    for (x, y), color in locked.items():
        shift = sum(1 for cy in full_rows if cy > y)
        new_y = y + shift
        new_locked[(x, new_y)] = color

    locked.clear()
    locked.update(new_locked)
    return num_cleared

def lock_piece(current, locked):
    for x, y in convert_shape_format(current):
        if y >= 0:
            locked[(x, y)] = current.color
    return clear_rows(locked)

def get_shape():
    idx = random.randrange(len(SHAPES))
    return Piece(COLS // 2, 0, idx)

def draw_text_middle(surface, text, size, color):
    font = pygame.font.SysFont("consolas", size, bold=True)
    label = font.render(text, True, color)
    surface.blit(label, (WIDTH // 2 - label.get_width() // 2,
                         HEIGHT // 2 - label.get_height() // 2))

def play_game(win):
    locked = {}
    current = get_shape()
    next_p = get_shape()
    clock = pygame.time.Clock()
    fall_time = 0
    fall_speed = 0.5
    score = 0
    paused = False

    run = True
    while run:
        dt = clock.tick(60) / 1000.0

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                if event.key == pygame.K_p:
                    paused = not paused
                if not paused:
                    if event.key == pygame.K_LEFT:
                        current.x -= 1
                        if not valid_space(current, locked): current.x += 1
                    if event.key == pygame.K_RIGHT:
                        current.x += 1
                        if not valid_space(current, locked): current.x -= 1
                    if event.key == pygame.K_DOWN:
                        current.y += 1
                        if not valid_space(current, locked): current.y -= 1
                    if event.key == pygame.K_UP:
                        current.rotate()
                        if not valid_space(current, locked):
                            for _ in range(3): current.rotate()
                    if event.key == pygame.K_SPACE:
                        while valid_space(current, locked):
                            current.y += 1
                        current.y -= 1
                        score += lock_piece(current, locked) * 100
                        current = next_p
                        next_p = get_shape()
                        if not valid_space(current, locked):
                            run = False

        if not paused:
            fall_time += dt
            if fall_time >= fall_speed:
                fall_time = 0
                current.y += 1
                if not valid_space(current, locked):
                    current.y -= 1
                    score += lock_piece(current, locked) * 100
                    current = next_p
                    next_p = get_shape()
                    if not valid_space(current, locked):
                        run = False

        # Draw game
        temp_grid = create_grid(locked)
        if not paused:
            for x, y in convert_shape_format(current):
                if y >= 0 and 0 <= x < COLS:
                    temp_grid[y][x] = current.color

        win.fill(BG)
        draw_grid(win, temp_grid)
        draw_side_panel(win, score, next_p)

        # Pause overlay
        if paused:
            overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, 140))  # semi-transparent black
            win.blit(overlay, (0, 0))
            draw_text_middle(win, "PAUSED", 80, (255, 220, 100))
            font = pygame.font.SysFont("consolas", 32)
            instr = font.render("Press P to resume", True, WHITE)
            win.blit(instr, (WIDTH // 2 - instr.get_width() // 2, HEIGHT // 2 + 80))

        pygame.display.flip()

    # Game Over → Play Again screen
    while True:
        win.fill(BG)
        draw_text_middle(win, "GAME OVER", 70, (220, 50, 50))
        font = pygame.font.SysFont("consolas", 36)
        restart_text = font.render("Press any key to play again", True, WHITE)
        esc_text = font.render("(or ESC to quit)", True, (180, 180, 180))
        win.blit(restart_text, (WIDTH // 2 - restart_text.get_width() // 2, HEIGHT // 2 + 40))
        win.blit(esc_text, (WIDTH // 2 - esc_text.get_width() // 2, HEIGHT // 2 + 90))
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    return False
                return True  # restart

def draw_text_middle(surface, text, size, color, shadow_color=(0,0,0)):
    font = pygame.font.SysFont("consolas", size, bold=True)
    # Shadow / outline for better visibility
    shadow = font.render(text, True, shadow_color)
    main_text = font.render(text, True, color)
    
    x = WIN_WIDTH // 2 - main_text.get_width() // 2
    y = HEIGHT // 2 - main_text.get_height() // 2
    
    # Draw shadow slightly offset
    surface.blit(shadow, (x - 2, y - 2))
    surface.blit(shadow, (x + 2, y + 2))
    surface.blit(shadow, (x - 2, y + 2))
    surface.blit(shadow, (x + 2, y - 2))
    
    # Main text on top
    surface.blit(main_text, (x, y))

def main_menu(win):
    while True:
        win.fill(BG)
        
        # Title - bigger and bold
        draw_text_middle(win, "TETRIS", 100, (100, 220, 255), shadow_color=(40,40,80))
        
        # Instructions - smaller font to prevent clipping
        font = pygame.font.SysFont("consolas", 38)
        start_text = font.render("Press any key to start", True, (220, 220, 255))
        instr = font.render("(P = pause in game)", True, (180, 180, 220))
        
        # Center using full window width
        win.blit(start_text, (WIN_WIDTH // 2 - start_text.get_width() // 2, HEIGHT // 2 + 80))
        win.blit(instr, (WIN_WIDTH // 2 - instr.get_width() // 2, HEIGHT // 2 + 140))
        
        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    pygame.quit()
                    sys.exit()
                # Start game loop
                while True:
                    play_again = play_game(win)
                    if not play_again:
                        pygame.quit()
                        sys.exit()

if __name__ == "__main__":
    pygame.init()
    win = pygame.display.set_mode((WIN_WIDTH, HEIGHT))
    pygame.display.set_caption("Tetris")
    main_menu(win)