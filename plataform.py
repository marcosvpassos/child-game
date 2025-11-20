import pgzrun
import random
from pygame import Rect
import os
os.environ["SDL_VIDEO_WINDOW_POS"] = "100,100"
os.environ["SDL_VIDEO_CENTERED"] = "0"
os.environ["SDL_VIDEO_ALLOW_SCREENSAVER"] = "0"
os.environ["SDL_HINT_VIDEO_HIGHDPI_DISABLED"] = "1"

BACKGROUND = "background1"
SOUNDS = {}

WIDTH = 960
HEIGHT = 600
TITLE = "Jump-in"

GRAVITY = 800
JUMP_STRENGTH = 432
HERO_SPEED = 200
VILLAIN_SPEED = 150

TILE_W = 24
TILE_H = 24
HERO_W = 24
HERO_H = 24
VILLAIN_W = 24
VILLAIN_H = 24
SPRITES={}
s = 24 

try:
    sheet = images.personagens
except AttributeError:
    print("--- ERRO ---")
    print("Arquivo 'personagens.png' não encontrado na pasta 'images/'.")
    exit()
hero_sprites = {
    "idle": [
        sheet.subsurface(Rect(0*s, 0*s, s, s))],
    "move": [
        sheet.subsurface(Rect(1*s, 0*s, s, s))],
    "jump": [
        sheet.subsurface(Rect(0*s, 0*s, s, s))]
}


villain_sprites = {
    "move": [
        sheet.subsurface(Rect(6*s, 1*s, s, s)),
        sheet.subsurface(Rect(7*s, 1*s, s, s)),
        sheet.subsurface(Rect(8*s, 2*s, s, s))]
}

try:
    sheet = images.plataformas
except AttributeError:
    print("--- ERRO ---")
    print("Arquivo 'personagens.png' não encontrado na pasta 'images/'.")
    exit()
SPRITES['plataform_0']  = sheet.subsurface(Rect(18, 90, 24, 24))
SPRITES['star']  = sheet.subsurface(Rect(144, 18, 18, 16))


class ShapeActor:
    def __init__(self, x, y, w, h):

        self.x = x
        self.y = y
        self.width = w
        self.height = h

    @property
    def rect(self):
        return Rect(self.x - self.width//2, self.y - self.height//2,
                    self.width, self.height)

    def colliderect(self, other):
        return self.rect.colliderect(other.rect)


class Hero(ShapeActor):
    def __init__(self, pos):
        super().__init__(pos[0], pos[1], HERO_W, HERO_H)
        self.velocity_y = 0
        self.is_on_ground = True
        self.state = 'move'
        self.facing_direction = 'right'

        self.frame_index = 0
        self.frame_time = 0.0
        self.sprites = hero_sprites

    def apply_physics(self, dt):
        self.velocity_y += GRAVITY * dt
        self.y += self.velocity_y * dt
        self.is_on_ground = False

        for p in platforms:
            if self.colliderect(p):

                # só corrige se estiver caindo
                if self.velocity_y > 0:
                    #sounds.highdown.play() 

                    self.y = p.rect.top - self.height//2
                    self.velocity_y = 0
                    self.is_on_ground = True

        if not self.is_on_ground:
            self.state = "jump"


    def jump(self):
        if self.is_on_ground:
            self.velocity_y = -JUMP_STRENGTH
            sounds.phasejump1.play() 

    def move(self, direction, dt):
        is_moving = False
        
        if direction == 'left':
            self.x -= HERO_SPEED * dt
            self.facing_direction = 'left'
            is_moving = True
        elif direction == 'right':
            self.x += HERO_SPEED * dt
            self.facing_direction = 'right'
            is_moving = True

        if self.is_on_ground:
            if is_moving:
                self.state = "move" 
            else:
                self.state="idle"

        frames = self.sprites[self.state]
        self.frame_time += dt
        if self.frame_time >= 0.15:
            self.frame_time = 0
            self.frame_index = (self.frame_index + 1) % len(frames)
    def get_sprite(self):
        return self.sprites[self.state][self.frame_index]

class Villain(ShapeActor):
    def __init__(self, pos):
        super().__init__(pos[0], pos[1], VILLAIN_W, VILLAIN_H)
        self.frame_index = 0
        self.frame_time = 0.0
        self.state = "move"
        self.sprites = villain_sprites
        music.set_volume(0.2)

        sounds.villain.play() 

    def move(self, dt):
      
        self.x -= VILLAIN_SPEED * dt
        frames = self.sprites[self.state]
        self.frame_time += dt
        if self.frame_time >= 0.2:
            self.frame_time = 0
            self.frame_index = (self.frame_index + 1) % len(frames)
    def get_sprite(self):
        return self.sprites["move"][self.frame_index]
    
class Star(ShapeActor):
     def __init__(self, pos):
        super().__init__(pos[0], pos[1],24,24)

hero = None
star=None
platforms = []
villains = []
game_state = "playing"
spawn_timer = 2.0


def initialize_game():
    global hero, game_state, spawn_timer, star
    platforms.clear()
    villains.clear()

    tiles = WIDTH // TILE_W + 2
    y = HEIGHT
    for i in range(tiles):
        x = i * TILE_W + TILE_W//2
        platforms.append(ShapeActor(x, y, TILE_W, TILE_H))

    y_control=0
    for sum in range(5, 1, -1):
        for i in range(sum):
            x = (24+((4-sum)*168)) + i * TILE_W
            y=576-(y_control*120)
            platforms.append(ShapeActor(x, y, TILE_W, TILE_H))
            if sum==2:
                star=Star((x+6,y-12))
        y_control=y_control+1


    hero = Hero((24, HEIGHT - 150))
    spawn_timer = 2.0
    game_state = "playing"


def draw():
    screen.blit(BACKGROUND, (0, 0)) 

    if game_state == "playing":

        for p in platforms:
            screen.blit(SPRITES['plataform_0'], p)

        st=star
        screen.blit(SPRITES['star'], st)

        sprite = hero.get_sprite()
        screen.blit(sprite, hero.rect.topleft)

        for v in villains:
            screen.blit(v.get_sprite(), v.rect.topleft)


    elif game_state == "game_over":
        screen.draw.text("GAME OVER",
                         center=(WIDTH//2, HEIGHT//2 - 30),
                         fontsize=60, color="red")
        screen.draw.text("Pressione ENTER para reiniciar",
                         center=(WIDTH//2, HEIGHT//2 + 30),
                         fontsize=30, color="black")
    else:
        screen.draw.text("YOU WON",
                         center=(WIDTH//2, HEIGHT//2 - 30),
                         fontsize=60, color="green")
        screen.draw.text("Pressione ENTER para reiniciar",
                         center=(WIDTH//2, HEIGHT//2 + 30),
                         fontsize=30, color="black")
def update(dt):
    global game_state, spawn_timer

    if game_state != "playing":
        return

    if keyboard.left:
        hero.move('left', dt)
    elif keyboard.right:
        hero.move('right', dt)
    elif keyboard.space:
        hero.jump()
    else:
        hero.move('none', dt)

    hero.apply_physics(dt)

    spawn_timer -= dt
    if spawn_timer <= 0:
        y = random.randint(200, HEIGHT - 150)
        villains.append(Villain((WIDTH + 50, y)))
        spawn_timer = random.uniform(1.5, 3.0)

    for v in villains[:]:
        v.move(dt)

        if v.x + VILLAIN_W < 0:
            villains.remove(v)

        if hero.colliderect(v):
            game_state = "game_over"
    if hero.colliderect(star):
            sounds.win.play() 
            game_state = "you_win"


def on_key_down(key):
    global game_state
    if game_state == "playing":
        if key in (keys.SPACE, keys.UP, keys.W):
            hero.jump()

    elif game_state == "game_over"or game_state=="you_win":
        if key == keys.RETURN:
            initialize_game()


initialize_game()

pgzrun.go()
