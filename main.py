import pygame
import random
import sys
import math
import copy

# Initialize Pygame
pygame.init()

# Constants
SCREEN_WIDTH = 400
SCREEN_HEIGHT = 600
FPS = 60
PIPE_SPAWN_DISTANCE = 220  # Distance between pipes

# Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
SKY_BLUE = (135, 206, 235)
GROUND_COLOR = (222, 216, 149)
PIPE_COLOR = (94, 201, 98)
PIPE_OUTLINE = (76, 175, 80)
BIRD_COLOR = (255, 215, 0)
BIRD_OUTLINE = (255, 165, 0)
TEXT_SHADOW_COLOR = (50, 50, 50)

# Game variables
gravity = 0.5
POPULATION_SIZE = 1000  
MUTATION_RATE = 0.1
MUTATION_STRENGTH = 0.2

class NeuralNetwork:
    def __init__(self):
        # Architecture: 4 inputs -> 6 hidden -> 1 output
        # Weights and biases initialized randomly
        self.w_ih = [[random.uniform(-1, 1) for _ in range(6)] for _ in range(4)]
        self.w_ho = [[random.uniform(-1, 1) for _ in range(1)] for _ in range(6)]
        self.b_h = [random.uniform(-1, 1) for _ in range(6)]
        self.b_o = [random.uniform(-1, 1) for _ in range(1)]

    def sigmoid(self, x):
        try:
            return 1 / (1 + math.exp(-x))
        except OverflowError:
            return 0 if x < 0 else 1

    def feed_forward(self, inputs):
        # Hidden layer
        hidden = []
        for i in range(6):
            sum_val = self.b_h[i]
            for j in range(4):
                sum_val += inputs[j] * self.w_ih[j][i]
            hidden.append(self.sigmoid(sum_val))
        
        # Output layer
        output = self.b_o[0]
        for i in range(6):
            output += hidden[i] * self.w_ho[i][0]
        return self.sigmoid(output)

    def mutate(self):
        # Mutate weights and biases
        for i in range(4):
            for j in range(6):
                if random.random() < MUTATION_RATE:
                    self.w_ih[i][j] += random.uniform(-MUTATION_STRENGTH, MUTATION_STRENGTH)
        
        for i in range(6):
            for j in range(1):
                if random.random() < MUTATION_RATE:
                    self.w_ho[i][j] += random.uniform(-MUTATION_STRENGTH, MUTATION_STRENGTH)
            
            if random.random() < MUTATION_RATE:
                self.b_h[i] += random.uniform(-MUTATION_STRENGTH, MUTATION_STRENGTH)
        
        if random.random() < MUTATION_RATE:
            self.b_o[0] += random.uniform(-MUTATION_STRENGTH, MUTATION_STRENGTH)

def crossover(parent1, parent2):
    child = NeuralNetwork()
    for i in range(4):
        for j in range(6):
            child.w_ih[i][j] = parent1.w_ih[i][j] if random.random() < 0.5 else parent2.w_ih[i][j]
            
    for i in range(6):
        for j in range(1):
            child.w_ho[i][j] = parent1.w_ho[i][j] if random.random() < 0.5 else parent2.w_ho[i][j]
        
        child.b_h[i] = parent1.b_h[i] if random.random() < 0.5 else parent2.b_h[i]
        
    child.b_o[0] = parent1.b_o[0] if random.random() < 0.5 else parent2.b_o[0]
    
    return child

class Bird(pygame.sprite.Sprite):
    def __init__(self, brain=None):
        super().__init__()
        self.image = pygame.Surface((34, 24), pygame.SRCALPHA)
        self.draw_bird()
        self.rect = self.image.get_rect(center=(100, SCREEN_HEIGHT // 2))
        self.velocity = 0
        self.rotation = 0
        
        # AI properties
        self.brain = brain if brain else NeuralNetwork()
        self.fitness = 0
        self.alive = True
        self.score = 0
        
    def draw_bird(self):
        # Draw a cute bird
        # Body
        pygame.draw.ellipse(self.image, BIRD_COLOR, (5, 5, 28, 18))
        pygame.draw.ellipse(self.image, BIRD_OUTLINE, (5, 5, 28, 18), 2)
        # Wing
        pygame.draw.ellipse(self.image, BIRD_OUTLINE, (8, 12, 12, 8))
        # Eye
        pygame.draw.circle(self.image, WHITE, (25, 10), 4)
        pygame.draw.circle(self.image, BLACK, (26, 10), 2)
        # Beak
        points = [(30, 12), (34, 14), (30, 16)]
        pygame.draw.polygon(self.image, (255, 140, 0), points)
        
    def update(self):
        if not self.alive:
            return

        self.velocity += gravity
        self.rect.centery += self.velocity
        
        # Rotation based on velocity
        self.rotation = max(-30, min(30, -self.velocity * 3))
        
        # Increase fitness for staying alive
        self.fitness += 1

    def jump(self):
        self.velocity = -7
        
    def think(self, pipes):
        # Find the closest pipe
        closest_pipe = None
        closest_dist = float('inf')
        
        for pipe in pipes:
            if pipe.rect.right > self.rect.left:
                dist = pipe.rect.left - self.rect.right
                if dist < closest_dist:
                    closest_dist = dist
                    closest_pipe = pipe
        
        if closest_pipe:
            # Find the bottom pipe of the closest pair
            bottom_pipe = None
            for pipe in pipes:
                if not hasattr(pipe, 'is_bottom') or not pipe.is_bottom:
                    continue
                if pipe.rect.right > self.rect.left:
                    if bottom_pipe is None or pipe.rect.left < bottom_pipe.rect.left:
                        bottom_pipe = pipe
            
            if bottom_pipe:
                # Normalize inputs
                input_y = self.rect.centery / SCREEN_HEIGHT
                input_vel = (self.velocity + 10) / 20
                input_dist = (bottom_pipe.rect.left - self.rect.right) / SCREEN_WIDTH
                gap_center = bottom_pipe.rect.top - (bottom_pipe.gap / 2)
                input_gap = gap_center / SCREEN_HEIGHT
                
                inputs = [input_y, input_vel, input_dist, input_gap]
                
                output = self.brain.feed_forward(inputs)
                if output > 0.5:
                    self.jump()

    def get_rotated_image(self):
        return pygame.transform.rotate(self.image, self.rotation)

class Pipe(pygame.sprite.Sprite):
    def __init__(self, x, height, inverted=False):
        super().__init__()
        self.width = 70
        self.gap = 150
        self.is_bottom = not inverted
        
        if not inverted:
            # Bottom pipe
            self.height = height
            self.image = pygame.Surface((self.width, self.height + 20), pygame.SRCALPHA)
            pygame.draw.rect(self.image, PIPE_COLOR, (0, 0, self.width, self.height))
            pygame.draw.rect(self.image, PIPE_OUTLINE, (0, 0, self.width, self.height), 3)
            pygame.draw.rect(self.image, PIPE_COLOR, (-5, 0, self.width + 10, 25))
            pygame.draw.rect(self.image, PIPE_OUTLINE, (-5, 0, self.width + 10, 25), 3)
            self.rect = self.image.get_rect(bottomleft=(x, SCREEN_HEIGHT - 50))
        else:
            # Top pipe
            top_height = SCREEN_HEIGHT - 50 - height - self.gap
            self.height = top_height
            self.image = pygame.Surface((self.width, top_height + 20), pygame.SRCALPHA)
            pygame.draw.rect(self.image, PIPE_COLOR, (0, 20, self.width, top_height))
            pygame.draw.rect(self.image, PIPE_OUTLINE, (0, 20, self.width, top_height), 3)
            pygame.draw.rect(self.image, PIPE_COLOR, (-5, top_height - 5, self.width + 10, 25))
            pygame.draw.rect(self.image, PIPE_OUTLINE, (-5, top_height - 5, self.width + 10, 25), 3)
            self.rect = self.image.get_rect(topleft=(x, 0))
            
        self.passed = False
        
    def update(self):
        self.rect.x -= 3
        if self.rect.right < 0:
            self.kill()

def create_pipe():
    random_pipe_height = random.randint(100, 350)
    bottom_pipe = Pipe(SCREEN_WIDTH + 50, random_pipe_height, False)
    top_pipe = Pipe(SCREEN_WIDTH + 50, random_pipe_height, True)
    return bottom_pipe, top_pipe

def draw_ground(screen, ground_x):
    pygame.draw.rect(screen, GROUND_COLOR, (ground_x, SCREEN_HEIGHT - 50, SCREEN_WIDTH, 50))
    pygame.draw.rect(screen, GROUND_COLOR, (ground_x + SCREEN_WIDTH, SCREEN_HEIGHT - 50, SCREEN_WIDTH, 50))
    for i in range(0, SCREEN_WIDTH * 2, 20):
        pygame.draw.line(screen, (200, 190, 120), (ground_x + i, SCREEN_HEIGHT - 50), 
                        (ground_x + i, SCREEN_HEIGHT - 45), 2)

def next_generation(birds, dead_birds):
    dead_birds.sort(key=lambda x: x.fitness, reverse=True)
    new_birds = []
    
    # Elitism
    for i in range(5):
        if i < len(dead_birds):
            new_bird = Bird(copy.deepcopy(dead_birds[i].brain))
            new_birds.append(new_bird)
    
    # Generate rest
    while len(new_birds) < POPULATION_SIZE:
        top_count = max(1, len(dead_birds) // 4)
        parent1 = dead_birds[random.randint(0, top_count-1)]
        parent2 = dead_birds[random.randint(0, top_count-1)]
        
        child_brain = crossover(parent1.brain, parent2.brain)
        child_brain.mutate()
        
        new_birds.append(Bird(child_brain))
        
    return new_birds

def main():
    screen = pygame.display.set_mode((SCREEN_WIDTH, SCREEN_HEIGHT))
    pygame.display.set_caption('Flappy Bird AI')
    clock = pygame.time.Clock()
    
    # Initialize population
    birds = pygame.sprite.Group()
    for _ in range(POPULATION_SIZE):
        birds.add(Bird())
        
    dead_birds = []
    
    pipe_group = pygame.sprite.Group()
    ground_rect = pygame.Rect(0, SCREEN_HEIGHT - 50, SCREEN_WIDTH, 50)
    
    # Initial pipe
    pipe_group.add(create_pipe())
    
    generation = 1
    ground_x = 0
    max_fitness = 0
    
    font = pygame.font.Font(None, 30)
    
    running = True
    while running:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
        
        # Spawn pipes based on distance
        if len(pipe_group) > 0:
            last_pipe = pipe_group.sprites()[-1]
            # Pipe spawns at SCREEN_WIDTH + 50
            # We want next pipe when current one has moved PIPE_SPAWN_DISTANCE
            # Current X is last_pipe.rect.x
            # Start X was SCREEN_WIDTH + 50
            # Distance moved = (SCREEN_WIDTH + 50) - last_pipe.rect.x
            if (SCREEN_WIDTH + 50) - last_pipe.rect.x >= PIPE_SPAWN_DISTANCE:
                pipe_group.add(create_pipe())
        else:
            pipe_group.add(create_pipe())
        
        # Draw sky
        for i in range(SCREEN_HEIGHT - 50):
            color = (min(255, 135 + i // 4), min(255, 206 + i // 8), 235)
            pygame.draw.line(screen, color, (0, i), (SCREEN_WIDTH, i))
            
        # Update pipes
        pipe_group.update()
        pipe_group.draw(screen)
        
        # Update birds
        alive_count = 0
        for bird in birds:
            if bird.alive:
                alive_count += 1
                bird.think(pipe_group)
                bird.update()
                
                # Check collisions
                if (pygame.sprite.spritecollide(bird, pipe_group, False) or 
                    bird.rect.top <= 0 or 
                    bird.rect.bottom >= ground_rect.top):
                    bird.alive = False
                    dead_birds.append(bird)
                
        # If all birds dead, next generation
        if alive_count == 0:
            birds.empty()
            new_bird_list = next_generation(birds, dead_birds)
            for b in new_bird_list:
                birds.add(b)
            dead_birds = []
            pipe_group.empty()
            generation += 1
            # Add initial pipe immediately
            pipe_group.add(create_pipe())
            continue

        # Draw alive birds
        for bird in birds:
            if bird.alive:
                rotated_bird = bird.get_rotated_image()
                bird_rect = rotated_bird.get_rect(center=bird.rect.center)
                screen.blit(rotated_bird, bird_rect)
                
                if bird.fitness > max_fitness:
                    max_fitness = bird.fitness

        # Scroll ground
        ground_x -= 2
        if ground_x <= -SCREEN_WIDTH:
            ground_x = 0
        draw_ground(screen, ground_x)
        
        # UI Stats
        def draw_text(text, pos):
            shadow = font.render(text, True, TEXT_SHADOW_COLOR)
            surface = font.render(text, True, WHITE)
            screen.blit(shadow, (pos[0]+1, pos[1]+1))
            screen.blit(surface, pos)

        draw_text(f'Gen: {generation}', (10, 10))
        draw_text(f'Alive: {alive_count}/{POPULATION_SIZE}', (10, 40))
        draw_text(f'Best Fitness: {max_fitness}', (10, 70))
        
        pygame.display.update()
        clock.tick(FPS)
        
    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()
