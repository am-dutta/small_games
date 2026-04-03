import pygame
import random
import sys

pygame.init()
pygame.display.set_caption("Brick Breaker ENDLESS - W:launch/restart  P:pause/resume • by Grok")

WIDTH, HEIGHT = 800, 600
screen = pygame.display.set_mode((WIDTH, HEIGHT))
clock = pygame.time.Clock()

# Colors
BLACK  = (0, 0, 0)
WHITE  = (255, 255, 255)
RED    = (220, 40, 40)
BLUE   = (60, 120, 220)
YELLOW = (240, 220, 60)
GREEN  = (60, 200, 80)
PURPLE = (200, 100, 200)

# Constants
TOP_Y = 40
ROW_SPACING = 28
BRICK_W = 60
BRICK_H = 20
BRICK_GAP = 4
COLS = 12
LEFT_MARGIN = (WIDTH - (COLS * BRICK_W + (COLS - 1) * BRICK_GAP)) // 2
colors = [RED, BLUE, GREEN, PURPLE, YELLOW]

class Paddle:
    def __init__(self):
        self.width = 100
        self.height = 16
        self.x = WIDTH // 2 - self.width // 2
        self.y = HEIGHT - 40
        self.speed = 10

    def move_left(self):
        self.x = max(0, self.x - self.speed)

    def move_right(self):
        self.x = min(WIDTH - self.width, self.x + self.speed)

    def draw(self):
        pygame.draw.rect(screen, WHITE, (self.x, self.y, self.width, self.height), border_radius=8)

class Ball:
    def __init__(self):
        self.reset()

    def reset(self):
        self.x = WIDTH // 2
        self.y = HEIGHT // 2
        self.radius = 4
        angle = random.uniform(-50, 50)
        speed = 4.2
        self.dx = speed * (angle / 50)
        self.dy = -speed

    def move(self):
        self.x += self.dx
        self.y += self.dy

    def draw(self):
        pygame.draw.circle(screen, YELLOW, (int(self.x), int(self.y)), self.radius)

class Brick:
    def __init__(self, x, y, color):
        self.rect = pygame.Rect(x, int(y), BRICK_W, BRICK_H)
        self.pos_y = float(y)
        self.color = color
        self.hit = False

    def update_pos(self, speed):
        self.pos_y += speed
        self.rect.y = int(self.pos_y)

    def draw(self):
        if not self.hit:
            pygame.draw.rect(screen, self.color, self.rect)
            pygame.draw.rect(screen, (40,40,40), self.rect, 2)

# Globals
paddle = Paddle()
ball = Ball()
bricks = []
current_row_id = 0
lives = 3
score = 0
font = pygame.font.SysFont("consolas", 26)
big_font = pygame.font.SysFont("consolas", 60, bold=True)
game_active = True
launched = False
paused = False  # NEW: Pause state

descend_speed = 0.05
difficulty_level = 0
difficulty_timer = 0

def spawn_new_row():
    global current_row_id
    y = TOP_Y
    color = colors[current_row_id % len(colors)]
    for col in range(COLS):
        x = LEFT_MARGIN + col * (BRICK_W + BRICK_GAP)
        bricks.append(Brick(x, y, color))
    current_row_id += 1

# Initial rows
for i in range(6):
    y = TOP_Y + i * ROW_SPACING
    color = colors[i % len(colors)]
    for col in range(COLS):
        x = LEFT_MARGIN + col * (BRICK_W + BRICK_GAP)
        bricks.append(Brick(x, y, color))
current_row_id = 6

difficulty_timer = pygame.time.get_ticks()

# Main loop
while True:
    clock.tick(60)
    keys = pygame.key.get_pressed()
    now = pygame.time.get_ticks()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            pygame.quit()
            sys.exit()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_w:
                if not game_active:
                    # RESTART
                    lives = 3
                    score = 0
                    bricks.clear()
                    current_row_id = 0
                    for i in range(6):
                        y = TOP_Y + i * ROW_SPACING
                        color = colors[i % len(colors)]
                        for col in range(COLS):
                            x = LEFT_MARGIN + col * (BRICK_W + BRICK_GAP)
                            bricks.append(Brick(x, y, color))
                    current_row_id = 6
                    ball.reset()
                    launched = False
                    paused = False  # Reset pause
                    game_active = True
                    descend_speed = 0.05
                    difficulty_level = 0
                    difficulty_timer = now
                elif not launched:
                    launched = True
            elif event.key == pygame.K_p and game_active:  # Pause toggle ONLY during active game
                paused = not paused

    if game_active and not paused:  # ALL UPDATES ONLY when active & unpaused
        # Paddle
        if keys[pygame.K_LEFT] or keys[pygame.K_a]:
            paddle.move_left()
        if keys[pygame.K_RIGHT] or keys[pygame.K_d]:
            paddle.move_right()

        # Ball
        if launched:
            ball.move()
        else:
            ball.x = paddle.x + paddle.width // 2
            ball.y = paddle.y - ball.radius - 5

        paddle_rect = pygame.Rect(paddle.x, paddle.y, paddle.width, paddle.height)

        # Ball walls
        if ball.x <= ball.radius or ball.x >= WIDTH - ball.radius:
            ball.dx *= -1
        if ball.y <= ball.radius:
            ball.dy *= -1

        # Ball vs Paddle
        ball_rect = pygame.Rect(ball.x - ball.radius, ball.y - ball.radius, ball.radius*2, ball.radius*2)
        if ball_rect.colliderect(paddle_rect) and ball.dy > 0:
            hit = (ball.x - paddle.x) / paddle.width - 0.5
            ball.dx = hit * 10
            ball.dy = -abs(ball.dy) - 0.3
            ball.y = paddle.y - ball.radius - 2

        # Bricks descend + remove
        for brick in bricks[:]:
            brick.update_pos(descend_speed)
            if brick.pos_y > HEIGHT + 50:
                bricks.remove(brick)

        # Spawn new row
        if bricks:
            top_y = min(b.pos_y for b in bricks)
            if top_y >= TOP_Y + ROW_SPACING:
                spawn_new_row()
        else:
            spawn_new_row()

        # Ball vs Bricks
        for brick in bricks:
            if not brick.hit and ball_rect.colliderect(brick.rect):
                brick.hit = True
                score += 10
                if abs(ball_rect.centery - brick.rect.centery) < abs(ball_rect.centerx - brick.rect.centerx):
                    ball.dy *= -1
                else:
                    ball.dx *= -1
                break

        # Paddle vs Bricks
        for brick in bricks[:]:
            if not brick.hit and brick.rect.colliderect(paddle_rect):
                brick.hit = True
                score += 10
                lives -= 1
                if lives <= 0:
                    game_active = False
                break

        # Ball lost
        if ball.y > HEIGHT + 60:
            lives -= 1
            if lives > 0:
                ball.reset()
                launched = False
            else:
                game_active = False

        # Difficulty ramp
        if now - difficulty_timer > 15000:
            difficulty_level += 1
            difficulty_timer = now
        descend_speed = 0.05 + difficulty_level * 0.02
        descend_speed = min(descend_speed, 0.8)

    # DRAW (always)
    screen.fill((10, 12, 20))
    paddle.draw()
    ball.draw()
    for b in bricks:
        b.draw()

    screen.blit(font.render(f"SCORE: {score}", True, WHITE), (20, 12))
    screen.blit(font.render(f"LIVES: {lives}", True, WHITE), (WIDTH - 130, 12))
    screen.blit(font.render(f"SPEED: {descend_speed:.2f}", True, (150,200,255)), (20, HEIGHT-30))

    # Launch text
    if game_active and not launched and not paused:
        txt = font.render("Press  W  to launch the ball", True, (140, 180, 255))
        screen.blit(txt, (WIDTH//2 - txt.get_width()//2, HEIGHT//2 + 60))

    # PAUSE OVERLAY
    if game_active and paused:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0,0,0, 180))
        screen.blit(overlay, (0,0))

        ptext = big_font.render("PAUSED", True, WHITE)
        screen.blit(ptext, (WIDTH//2 - ptext.get_width()//2, HEIGHT//2 - 40))

        rtext = font.render("Press  P  to resume", True, (180, 220, 255))
        screen.blit(rtext, (WIDTH//2 - rtext.get_width()//2, HEIGHT//2 + 20))

    # GAME OVER
    if not game_active:
        overlay = pygame.Surface((WIDTH, HEIGHT), pygame.SRCALPHA)
        overlay.fill((0,0,0, 180))
        screen.blit(overlay, (0,0))

        msg = "GAME OVER"
        col = RED
        t = big_font.render(msg, True, col)
        screen.blit(t, (WIDTH//2 - t.get_width()//2, HEIGHT//2 - 80))

        fs = font.render(f"Final Score: {score}", True, WHITE)
        screen.blit(fs, (WIDTH//2 - fs.get_width()//2, HEIGHT//2 - 20))

        r = font.render("Press  W  to play again", True, WHITE)
        screen.blit(r, (WIDTH//2 - r.get_width()//2, HEIGHT//2 + 40))

    pygame.display.flip()