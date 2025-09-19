import pygame
import math, random, os

os.environ["SDL_IME_SHOW_UI"] = "1"

pygame.init()
pygame.mixer.init()


fullscreen = True

pygame.key.stop_text_input()

text_font_default = "fonts/SourceHanSansHWSC-VF.otf"
font_default = pygame.font.Font(text_font_default, 30)
screen = pygame.display.set_mode((1280, 720), pygame.FULLSCREEN if fullscreen else pygame.SHOWN)

button_sound_default = pygame.mixer.Sound("sounds/pat.wav")

class Scene:
    dt = 0
    def __init__(self, group = pygame.sprite.Group()):
        self.group = group
        self.alerting = False
        self.alert_box = None
        self.alert_text = None
    def init(self):
        pass
    def alert(self, *texts, pos = None):
        self.alerting = True
        self.alert_text = [font_default.render(text, True, "black") for text in texts]
        text_rects = [text.get_rect() for text in self.alert_text]
        width = max([rect.width for rect in text_rects])
        height = sum([rect.height for rect in text_rects])
        box_rect = pygame.Rect(0, 0, 0, 0)
        box_rect.width = width + 20
        box_rect.height = height + 20
        if pos is not None:
            box_rect.topleft = pos
            self.alert_box = Box(box_rect.topleft, box_rect.size, "gold1", border_step=20, border_color="red")
            for i in range(len(self.alert_text)):
                self.alert_box.image.blit(self.alert_text[i], (10, 10 + sum([rect.height for rect in text_rects[:i]])))
            return

        box_rect.center = screen.get_rect().center
        self.alert_box = Box(box_rect.topleft, box_rect.size, "gold1", border_step=20, border_color="red")
        for i in range(len(self.alert_text)):
            self.alert_box.image.blit(self.alert_text[i], (10 + width // 2 - text_rects[i].width // 2, 10 + sum([rect.height for rect in text_rects[:i]])))


    def handle_event(self, event):
        if self.alerting:
            if event.type == pygame.KEYDOWN or event.type == pygame.MOUSEBUTTONDOWN:
                self.alerting = False
                return True
    def update(self, dt):
        self.dt = dt
        if self.alerting:
            self.alert_box.update(dt)
        self.group.update()
    def draw(self):
        self.group.draw(screen)
        if self.alerting:
            mask = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            mask.fill((0, 0, 0, 128))
            screen.blit(mask, (0, 0))
            self.alert_box.draw()

def rect_border_pos(rect, length): # clockwise from topleft
    c = 2 * (rect.width + rect.height)
    length = length % c
    lengths = [rect.width, rect.height, rect.width, rect.height]
    points = [rect.topleft, rect.topright, rect.bottomright, rect.bottomleft]
    directions = [(1, 0), (0, 1), (-1, 0), (0, -1)]
    for i in range(4):
        if length <= lengths[i]:
            return points[i][0] + directions[i][0] * length, points[i][1] + directions[i][1] * length
        length -= lengths[i]

def random_border_pos(rect, length):
    pos =  rect_border_pos(rect, length)
    return pos[0] + random.randint(-1, 1), pos[1] + random.randint(-1, 1)

class Box:
    def __init__(self, pos, size, color, border_step = 20, border_color = "darkolivegreen"):
        self.rect = pygame.Rect(pos, size)
        self.image = pygame.Surface(size, pygame.SRCALPHA)
        self.image.fill(color)
        self.color = color
        self.border_color = border_color
        self.border_step = border_step
        self.border_points = []
        self.update_border()
        self.timer = 0
    def draw(self):
        screen.blit(self.image, self.rect.topleft)
        pygame.draw.lines(screen, self.border_color, True, self.border_points, 4)
    def update_border(self):
        pointy_points = [self.rect.width, self.rect.height + self.rect.width, 2 * self.rect.width + self.rect.height]
        self.border_points.clear()
        for i in range(0, 2 * (self.rect.width + self.rect.height), self.border_step):
            self.border_points.append(random_border_pos(self.rect, i))
            for j in pointy_points:
                if i < j < i + self.border_step:
                    self.border_points.append(random_border_pos(self.rect, j))
                    break
    def update(self, dt):
        self.timer += dt
        if self.timer > 0.2:
            self.timer = 0
            self.update_border()

    def reshape(self, rect):
        self.rect = rect
        self.image = pygame.Surface(rect.size, pygame.SRCALPHA)
        self.image.fill(self.color)
        self.update_border()


class Button(Box):
    def __init__(self, pos, size, color, text, callback, font = text_font_default, padding = 5, text_color = "black", selected_color = "grey", border_step = 5, border_color = "gold4", sound = button_sound_default):
        Box.__init__(self, pos, size, color, border_step, border_color)
        self.unselected_color = pygame.Color(color)
        self.selected_color = selected_color
        self.selected = False
        self.text = text
        self.font = pygame.font.Font(font, size[1] - 2 * padding)
        self.text_color = text_color
        self.text_image = self.font.render(self.text, True, self.text_color)
        self.text_rect = self.text_image.get_rect()
        self.text_rect.center = self.rect.center
        self.callback = callback
        self.sound = sound
        self.sound.set_volume(0.3)
        if self.callback is None:
            self.callback = lambda : None
    def change_text(self, text):
        self.text = text
        self.text_image = self.font.render(self.text, True, self.text_color)
        self.text_rect = self.text_image.get_rect()
        self.text_rect.center = self.rect.center

    def draw(self):
        super().draw()
        screen.blit(self.text_image, self.text_rect.topleft)
    def mouse_down_callback(self, pos):
        if self.rect.collidepoint(pos):
            self.sound.play()
            self.image.fill(self.selected_color)
            self.selected = True
    def mouse_up_callback(self, pos):
        if self.selected:
            self.image.fill(self.unselected_color)
            self.selected = False
            if self.rect.collidepoint(pos):
                self.callback()

class Menu(Box):
    padding = 15
    button_space = 10
    width = 400
    button_height = 30
    def __init__(self, *buttons):
        self.buttons = list(buttons)
        height = Menu.padding * 2 + len(self.buttons) * (Menu.button_height + Menu.button_space) - Menu.button_space
        Box.__init__(self, ((screen.get_width() - Menu.width) // 2, (screen.get_height() - height) // 2), (Menu.width, height), "snow3", border_step=20, border_color="navy")
        for i in range(len(self.buttons)):
            button = self.buttons[i]
            button.rect.topleft = (self.rect.left + Menu.padding, self.rect.top + Menu.padding + i * (Menu.button_height + Menu.button_space))
            button.rect.width = self.rect.width - 2 * Menu.padding
            button.image = pygame.Surface(button.rect.size, pygame.SRCALPHA)
            button.image.fill(button.unselected_color)
            button.text_rect.center = button.rect.center
            button.update_border()
    def add_button(self, button, pos = 0):
        self.buttons.insert(pos, button)
        height = Menu.padding * 2 + len(self.buttons) * (Menu.button_height + Menu.button_space) - Menu.button_space
        self.rect.height = height
        self.image = pygame.Surface(self.rect.size, pygame.SRCALPHA)
        self.image.fill(self.color)
        for i in range(len(self.buttons)):
            button = self.buttons[i]
            button.rect.topleft = (self.rect.left + Menu.padding, self.rect.top + Menu.padding + i * (Menu.button_height + Menu.button_space))
            button.rect.width = self.rect.width - 2 * Menu.padding
            button.image = pygame.Surface(button.rect.size, pygame.SRCALPHA)
            button.image.fill(button.unselected_color)
            button.text_rect.center = button.rect.center

    def draw(self):
        super().draw()
        for button in self.buttons:
            button.draw()


node_font = "fonts/润植家康熙字典美化体.ttf"

class BasicTextObj(pygame.sprite.Sprite):
    def __init__(self, text, pos = (0,0), size = 30, font = node_font):
        super().__init__()
        self.text = text
        self.font = pygame.font.Font(font, size)
        self.fg_color = "black"
        self.bg_color = "cyan"
        self.image = self.font.render(self.text, True, self.fg_color, self.bg_color)
        self.rect = self.image.get_rect()
        self.rect.center = pos
    def set_fg_color(self, color):
        self.fg_color = color
        self.image = self.font.render(self.text, True, self.fg_color, self.bg_color)
    def set_bg_color(self, color):
        self.bg_color = color
        self.image = self.font.render(self.text, True, self.fg_color, self.bg_color)
        

class PhysicObj(BasicTextObj):
    def __init__(self, text, pos = (0,0), mass = 100):
        BasicTextObj.__init__(self, text, pos)
        self.x = pos[0]
        self.y = pos[1]
        self.vx = 0
        self.vy = 0
        self.mass = mass
    def apply(self, force, dt):
        self.vx += force[0] * dt / self.mass
        self.vy += force[1] * dt / self.mass
    def f_move(self, x, y):
        self.x += x
        self.y += y
        self.rect.center = (int(self.x), int(self.y))
    def update_pos(self, dt):
        self.x += self.vx * dt
        self.y += self.vy * dt
        self.rect.center = (int(self.x), int(self.y))
        if self.rect.left < 0:
            self.vx = math.fabs(self.vx)
            self.rect.left = 0
        elif self.rect.right > screen.get_width():
            self.vx = -math.fabs(self.vx)
            self.rect.right = screen.get_width()
        if self.rect.top < 0:
            self.vy = math.fabs(self.vy)
            self.rect.top = 0
        elif self.rect.bottom > screen.get_height():
            self.vy = -math.fabs(self.vy)
            self.rect.bottom = screen.get_height()

class DampObj(PhysicObj):
    decay = 0.7 #per second
    def update_pos(self, dt):
        super().update_pos(dt)
        factor = self.decay ** dt
        self.vx *= factor
        self.vy *= factor

class TextBoxScrollable(Box):
    margin = 40
    padding = 25
    def __init__(self, text_list, rect, font = text_font_default):
        Box.__init__(self, rect.topleft, rect.size, "snow3", border_step=20, border_color="navy")
        size = 20
        self.font_size = size
        self.font_dir = font
        self.font = pygame.font.Font(font, size)
        self.text_height = self.font.size("国")[1]
        self.text_list = text_list
        self.line_images = [self.font.render(i, True, "grey7") for i in self.text_list]
        self.text_width_max = max([i.get_width() for i in self.line_images])
        self.x_offset = TextBoxScrollable.padding
        self.y_offset = TextBoxScrollable.padding
    def set_font_size(self, size):
        self.font_size = size
        self.font = pygame.font.Font(self.font_dir, size)
        self.text_height = self.font.size("国")[1]
        self.text_width_max = max([i.get_width() for i in self.line_images])
    def set_content(self, text_list):
        self.text_list = text_list
        self.line_images = [self.font.render(i, True, "grey7") for i in self.text_list]
        self.text_width_max = max([i.get_width() for i in self.line_images])
        self.set_offset(self.x_offset, self.y_offset)
    def set_offset(self, x, y):
        self.x_offset = x
        self.y_offset = y
        self.x_offset = max(self.x_offset, -self.text_width_max - TextBoxScrollable.padding + self.rect.width)
        self.x_offset = min(self.x_offset, TextBoxScrollable.padding)
        self.y_offset = max(self.y_offset, -len(self.text_list) * self.text_height - TextBoxScrollable.padding + self.rect.height)
        self.y_offset = min(self.y_offset, TextBoxScrollable.padding)
    def scroll(self, x, y):
        self.set_offset(self.x_offset + x, self.y_offset + y)

    def visible_range(self):
        start_index = max(0, -self.y_offset // self.text_height)
        end_index = min(len(self.text_list), (-self.y_offset + self.rect.height) // self.text_height + 2)
        return range(start_index, end_index)

    def draw(self):
        self.image.fill(self.color)
        for i in self.visible_range():
            self.image.blit(self.line_images[i], (self.x_offset, self.y_offset + i * self.text_height))
        Box.draw(self)
