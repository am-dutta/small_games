import pygame
import random
import sys

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
GRAVITY = 0.25
FLAP_STRENGTH = -6
PIPE_SPEED = 3
PIPE_GAP = 160

# Setup Screen
screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
pygame.display.set_caption("Flappy Bird - Image Edition")
clock = pygame.time.Clock()
font = pygame.font.SysFont(None, 36)

# --- LOAD IMAGES ---
try:
    # .convert() makes the game run smoother by matching image format to display
    bg_surface = pygame.image.load('background.png').convert()
    # scale background to fit our screen
    bg_surface = pygame.transform.scale(bg_surface, (SCREEN_WIDTH, SCREEN_HEIGHT))
    
    # .convert_alpha() is crucial for sprites with transparency (like the bird)
    bird_surface = pygame.image.load('bird.png').convert_alpha()
    # Adjust size if your bird image is too big/small
    bird_surface = pygame.transform.scale(bird_surface, (40, 30))
except Exception as e:
    print(f"Error loading images: {e}")
    print("Ensure 'bird.png' and 'background.png' are in the same folder.")
    sys.exit()

class Bird:
    def __init__(self):
        self.image = bird_surface
        self.rect = self.image.get_rect(center=(70, SCREEN_HEIGHT // 2))
        self.velocity = 0

    def flap(self):
        self.velocity = FLAP_STRENGTH

    def update(self):
        self.velocity += GRAVITY
        self.rect.y += int(self.velocity)

    def draw(self):
        # Rotate bird based on velocity for a "diving" effect
        rotated_bird = pygame.transform.rotate(self.image, -self.velocity * 3)
        screen.blit(rotated_bird, self.rect)

class Pipe:
    def __init__(self, x):
        self.x = x
        self.width = 60
        self.gap_y = random.randint(100, 350)
        self.passed = False
        self.top_rect = pygame.Rect(self.x, 0, self.width, self.gap_y)
        self.bottom_rect = pygame.Rect(self.x, self.gap_y + PIPE_GAP, self.width, SCREEN_HEIGHT)

    def update(self):
        self.x -= PIPE_SPEED
        self.top_rect.x = self.x
        self.bottom_rect.x = self.x

    def draw(self):
        # We'll keep the pipes green for now, or you can add a pipe image here later!
        pygame.draw.rect(screen, (115, 191, 46), self.top_rect)
        pygame.draw.rect(screen, (115, 191, 46), self.bottom_rect)
        pygame.draw.rect(screen, (0, 0, 0), self.top_rect, 2)
        pygame.draw.rect(screen, (0, 0, 0), self.bottom_rect, 2)

def reset_game():
    return Bird(), [Pipe(SCREEN_WIDTH + 100)], 0

def main():
    bird, pipes, score = reset_game()
    state = 'START'
    bg_x = 0 # For moving background
    running = True

    while running:
        # 1. HANDLE EVENTS
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_SPACE:
                    if state == 'START': state = 'PLAYING'
                    elif state == 'PLAYING': bird.flap()
                if event.key == pygame.K_r and state == 'GAMEOVER':
                    bird, pipes, score = reset_game()
                    state = 'PLAYING'

        # 2. UPDATE LOGIC
        if state == 'PLAYING':
            bird.update()
            bg_x -= 1 # Move background slowly
            if bg_x <= -SCREEN_WIDTH: bg_x = 0

            if pipes[-1].x < SCREEN_WIDTH - 200:
                pipes.append(Pipe(SCREEN_WIDTH))
            
            for pipe in pipes:
                pipe.update()
                if bird.rect.colliderect(pipe.top_rect) or bird.rect.colliderect(pipe.bottom_rect):
                    state = 'GAMEOVER'
                if not pipe.passed and pipe.x + pipe.width < bird.rect.left:
                    score += 1
                    pipe.passed = True
            
            pipes = [p for p in pipes if p.x + p.width > 0]
            if bird.rect.top <= 0 or bird.rect.bottom >= SCREEN_HEIGHT:
                state = 'GAMEOVER'

        # 3. DRAW EVERYTHING
        # Draw background twice for seamless scrolling
        screen.blit(bg_surface, (bg_x, 0))
        screen.blit(bg_surface, (bg_x + SCREEN_WIDTH, 0))

        for pipe in pipes: pipe.draw()
        bird.draw()
        
        # HUD / Text
        score_surf = font.render(f"Score: {score}", True, (255, 255, 255))
        screen.blit(score_surf, (10, 10))

        if state == 'START':
            msg = font.render("PRESS SPACE TO START", True, (0, 0, 0))
            screen.blit(msg, (SCREEN_WIDTH//2 - 130, SCREEN_HEIGHT//2))
        elif state == 'GAMEOVER':
            msg = font.render(f"GAME OVER! SCORE: {score}", True, (200, 0, 0))
            retry = font.render("PRESS R TO RESTART", True, (0, 0, 0))
            screen.blit(msg, (SCREEN_WIDTH//2 - 140, SCREEN_HEIGHT//2 - 20))
            screen.blit(retry, (SCREEN_WIDTH//2 - 110, SCREEN_HEIGHT//2 + 20))

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()

if __name__ == "__main__":
    main()