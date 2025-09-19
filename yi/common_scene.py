import time

import pygame
import random
import json

from yi import game_basic
from yi.game_basic import screen, Box, Button, Menu

text_font = game_basic.text_font_default

font = pygame.font.Font(text_font, 20)

title_font = pygame.font.Font("fonts/SourceHanSerifSC-Bold.otf", 100)

node_counter = 0
node_list = []

def add_node(node):
    global node_counter
    node_counter += 1
    node_list.append(node)
    return node_counter - 1

class CutsceneNode:
    def __init__(self, text, next_ = None, side_effect = lambda : None):
        self.text = text
        self.next = next_
        self.side_effect = side_effect
        self.index = add_node(self)
    def tree(self, next_):
        self.next = next_
        return self


choice_nodes = set()

class ChoiceNode:
    width = 200
    button_space = 10
    button_height = 30
    def __init__(self, text, nodes, names, side_effects = None):
        self.text = text
        self.nodes = nodes
        self.names = names
        self.buttons = [None] * len(nodes)
        self.side_effects = side_effects
        if side_effects is None:
            self.side_effects = [lambda : None] * len(nodes)
        self.index = add_node(self)
        choice_nodes.add(self)

    def set_scene_node(self, scene, i):
        scene.current_node = self.nodes[i]
        if hasattr(self.nodes[i].text, '__call__'):
            self.nodes[i].text = self.nodes[i].text()
        scene.animation_progress = self.nodes[i].text.find("\n")
        scene.set_main_buttons()
    def button_init_i(self, scene, i):
        y0 = (screen.get_height() - CommonScene.margin * 2 - CommonScene.box_height - len(self.names) * (ChoiceNode.button_height + ChoiceNode.button_space)) // 2 + CommonScene.margin
        if hasattr(self.nodes[i], "__call__"):
            button = Button(((screen.get_width() - ChoiceNode.width) // 2, y0 + (ChoiceNode.button_space + ChoiceNode.button_height) * i), (ChoiceNode.width, ChoiceNode.button_height), "lemonchiffon", self.names[i], self.nodes[i], border_step=10, border_color="palegreen3")
        else:
            button = Button(((screen.get_width() - ChoiceNode.width) // 2, y0 + (ChoiceNode.button_space + ChoiceNode.button_height) * i), (ChoiceNode.width, ChoiceNode.button_height), "lemonchiffon", self.names[i], lambda: self.side_effects[i]() or self.set_scene_node(scene, i), border_step=10, border_color="palegreen3")
        width = max(button.text_image.get_width() + 10, ChoiceNode.width)
        button.reshape(pygame.Rect(
            ((screen.get_width() - width) // 2, y0 + (ChoiceNode.button_space + ChoiceNode.button_height) * i),
            (width, ChoiceNode.button_height)))
        return button

    def button(self, scene, i):
        if self.buttons[i] is None:
            self.buttons[i] = self.button_init_i(scene, i)
        return self.buttons[i]
    # 按钮逻辑过于杂乱，主要比较怕它遍历的时候惰性求值。人生苦短，没有银弹。
    # upd: 似乎把i放到默认参数里就能就地求值了。9 usages, 重构暂且搁置，能跑则先不动。

    def tree(self, *nodes):
        self.nodes = list(nodes)
        return self

class InputNode:
    def __init__(self, text, next_ = None, out_func = lambda x : None):
        self.text = text
        self.next = next_
        self.input_text = ""
        self.out_func = out_func
        self.text_image = game_basic.font_default.render(self.input_text, True, "white")
        img_rect = self.text_image.get_rect()
        img_rect.center = (screen.get_width() // 2, (screen.get_height() - CommonScene.margin * 2 - CommonScene.box_height) // 2 + CommonScene.margin)
        self.box = Box((img_rect.left - 5, img_rect.top - 5), (img_rect.width + 10, img_rect.height + 10), (0, 0, 0, 60), border_color="white")
        self.index = add_node(self)

    def update_image(self):
        self.text_image = game_basic.font_default.render(self.input_text, True, "white")
        img_rect = self.text_image.get_rect()
        img_rect.center = (screen.get_width() // 2, (screen.get_height() - CommonScene.margin * 2 - CommonScene.box_height) // 2 + CommonScene.margin)
        self.box = Box((img_rect.left - 5, img_rect.top - 5), (img_rect.width + 10, img_rect.height + 10), (0, 0, 0, 60), border_color="white")
        self.box.image.blit(self.text_image, (5, 5))
        pygame.key.set_text_input_rect(self.box.rect)


def cutscene_str(name, text):
    return f"{name}：\n* {text}"

class LinearCutscene:
    def __init__(self, *texts):
        self.nodes = [CutsceneNode(text) for text in texts]
        for i in range(len(self.nodes) - 1):
            self.nodes[i].next = self.nodes[i + 1]

    def tree(self, next_):
        self.nodes[-1].next = next_
        return self.nodes[0]


def loop_cutscene(*texts):
    head = CutsceneNode(texts[0])
    current = head
    for text in texts[1:]:
        current.next = CutsceneNode(text, head)
        current = current.next
    return head

class ShakingAnimation(pygame.sprite.Sprite):
    def __init__(self, fps = 5, *paths):
        pygame.sprite.Sprite.__init__(self)
        self.images = [pygame.image.load(path) for path in paths]
        self.image = self.images[0]
        self.rect = self.image.get_rect()
        self.index = 0
        self.delta = 1 / fps
        self.timer = 0
        self.rect.topleft = (0, 0)
    def update(self, dt):
        self.timer += dt
        if self.timer > self.delta:
            self.timer -= self.delta
            self.index = (self.index + 1) % len(self.images)
            self.image = self.images[self.index]
class VirtualClassmate(pygame.sprite.Sprite):
    blank_image_path = "images/vcm_blank.png"
    def __init__(self, face_path):
        pygame.sprite.Sprite.__init__(self)
        self.image = pygame.image.load(VirtualClassmate.blank_image_path)
        self.face = pygame.image.load(face_path)
        self.image.blit(self.face, (0, 0))
        self.rect = self.image.get_rect()
        self.rect.topleft = (0, 0)

class SceneAnimation:
    linear = lambda a, b, xi: a + (b - a) * xi
    quadratic = lambda a, b, xi: a + xi ** 2 * (b - a) * 2 if xi < 0.5 else b - (1 - xi) ** 2 * (b - a) * 2
    def __init__(self, start, end, time, func, func_interp = linear):
        self.start = start
        self.end = end
        self.time = time
        self.func = func
        self.timer = 0
        self.func_interp = func_interp
    def update(self, dt):
        self.timer += dt
        if self.timer > self.time:
            self.func(self.end)
            return True
        self.func(self.func_interp(self.start, self.end, self.timer / self.time))

talk_sound_default = pygame.mixer.Sound("sounds/talk_default.wav")
talk_sound_default.set_volume(0.3)

def game_save(data: dict, save_slot: int):
    with open(f"savefile_{save_slot}.json", "w") as f:
        json.dump(data, f)


def game_load(save_slot: int):
    try:
        with open(f"savefile_{save_slot}.json", "r") as f:
            return json.load(f)
    except FileNotFoundError:
        return None

rainbow_width = 30
rainbow_color_names = [f"grey{random.randint(0,100)}" for i in range(7)]
rainbow_colors = [pygame.Color(i) // pygame.Color(4, 4, 4) for i in rainbow_color_names]
def draw_rainbow_bg(offset):
    offset %= rainbow_width * len(rainbow_colors)
    offset -= rainbow_width * len(rainbow_colors)
    i = 0
    while i * rainbow_width + offset < screen.get_width() + screen.get_height():
        pygame.draw.polygon(screen, rainbow_colors[i % 7], ((i * rainbow_width + offset, 0), ((i + 1) * rainbow_width + offset, 0), (0, (i + 1) * rainbow_width + offset), (0, i * rainbow_width + offset)))
        i += 1
class MainMenuScene(game_basic.Scene):
    def __init__(self):
        game_basic.Scene.__init__(self)
        self.bg_image = pygame.Surface((screen.get_width(), screen.get_height()))
        self.title_image = title_font.render("㸚爻乂", True, "darkolivegreen4")
        self.title_rect = self.title_image.get_rect()
        self.title_rect.centerx = screen.get_width() // 2
        self.title_rect.top = 50
        self.font = pygame.font.Font(text_font, 20)
        self.bg_image.fill("grey21")
        #修改回调函数为show_save_menu
        self.buttons = [
            Button((0, 0), (300, 50), "cyan", "开始游戏", lambda: None, border_step=10),
            Button((0, 0), (300, 50), "cyan", "加载游戏", lambda: None, border_step=10)
        ]
        self.buttons[0].rect.center = (screen.get_width() // 2, screen.get_height() // 2 - 50)
        self.buttons[0].text_rect.center = (screen.get_width() // 2, screen.get_height() // 2 - 50)
        self.buttons[1].rect.center = (screen.get_width() // 2, screen.get_height() // 2 + 50)
        self.buttons[1].text_rect.center = (screen.get_width() // 2, screen.get_height() // 2 + 50)
        self.timer = 0
    def handle_event(self, event):
        if game_basic.Scene.handle_event(self, event):
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for button in self.buttons:
                button.mouse_down_callback(event.pos)
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            for button in self.buttons:
                button.mouse_up_callback(event.pos)
    def update(self, dt):
        self.timer += dt
        game_basic.Scene.update(self, dt)
        for button in self.buttons:
            button.update(dt)
    def draw(self):
        draw_rainbow_bg(self.timer * 100)
        for button in self.buttons:
            button.draw()
        screen.blit(self.title_image, self.title_rect)
        game_basic.Scene.draw(self)

start_scene = MainMenuScene()

spr_bacon = ShakingAnimation(5, *tuple(f"images/bacon{i}.png" for i in range(1, 4)))
spr_vcm01 = VirtualClassmate("images/vcm_face_owo_1.png")
spr_vcm02 = VirtualClassmate("images/vcm_face_owo_2.png")
spr_crowd = ShakingAnimation(5, "images/crowd.png")
spr_sup = ShakingAnimation(5, "images/sup.png")

def open_save_menu():
    save_menu = SaveMenuScene()
    set_scene(save_menu)

class CommonScene(game_basic.Scene):
    timer = 0
    margin = 40
    padding = 10
    box_height = 190
    def __init__(self, node):
        game_basic.Scene.__init__(self)
        self.chr_name = None
        self.save_slot = -1
        self.bg_image = pygame.transform.scale(pygame.image.load("images/bg_cr.png"), (screen.get_width(), screen.get_height()))
        self.fg_sprites = pygame.sprite.Group()
        spr_bacon.add(self.fg_sprites)
        box_height = CommonScene.box_height
        box_width = screen.get_width() - 2 * CommonScene.margin
        self.text_box = Box((CommonScene.margin, screen.get_height() - CommonScene.margin - box_height), (box_width, box_height), (0, 0, 0, 128))
        self.text_hidden = False
        self.active_buttons = []
        self.additional_boxes = []
        self.animations = []
        self.data_dict = {}
        self.bg_id = 0
        menu_buttons = list()
        menu_buttons.append(Button((0, 0), ((Menu.width - 2 * Menu.padding) // 10 * 10, Menu.button_height), "cyan", "返回游戏", self.return_to_game, border_step=10))
        menu_buttons.append(Button((0, 0), ((Menu.width - 2 * Menu.padding) // 10 * 10, Menu.button_height), "cyan", "保存游戏", lambda: self.save() or self.alert("保存成功。"), border_step=10))
        menu_buttons.append(Button((0, 0), ((Menu.width - 2 * Menu.padding) // 10 * 10, Menu.button_height), "cyan", "读取游戏", open_save_menu, border_step=10))
        menu_buttons.append(Button((0, 0), ((Menu.width - 2 * Menu.padding) // 10 * 10, Menu.button_height), "cyan", "保存并退出游戏", lambda: self.save() or pygame.event.post(pygame.event.Event(pygame.QUIT)), border_step=10))

        self.menu = Menu(*tuple(menu_buttons))
        self.menu_shown = False
        self.font = pygame.font.Font(text_font, 20)
        self.current_node = node
        self.set_main_buttons()
        self.animation_progress = 0
        self.animation_speed = 40

    def set_bg_id(self, id):
        self.bg_id = id

    def set_bg(self, id):
        self.bg_id = id
        if id == -1:
            self.bg_image = pygame.transform.scale(pygame.image.load("images/bg_cr.png"),
                                                   (screen.get_width(), screen.get_height()))
            self.set_fg_spr()
        if id == 0:
            self.bg_image = pygame.transform.scale(pygame.image.load("images/bg_cr.png"),
                                                   (screen.get_width(), screen.get_height()))
            self.set_fg_spr(spr_bacon)
            for image in spr_bacon.images:
                image.set_alpha(255)
            spr_bacon.rect.topleft = (0, 0)
        elif id == 1:
            self.bg_image = pygame.transform.scale(pygame.image.load("images/bg_cr.png"),
                                                   (screen.get_width(), screen.get_height()))
            self.set_fg_spr(spr_bacon, spr_vcm01)
            for image in spr_bacon.images:
                image.set_alpha(255)
            spr_vcm01.image.set_alpha(255)
            spr_bacon.rect.topleft = (-300, 0)
            spr_vcm01.rect.topleft = (0, 0)
        elif id == 2:
            self.bg_image = pygame.transform.scale(pygame.image.load("images/bg_cr.png"),
                                                   (screen.get_width(), screen.get_height()))
            self.set_fg_spr(spr_bacon, spr_vcm02)
            for image in spr_bacon.images:
                image.set_alpha(255)
            spr_vcm02.image.set_alpha(255)
            spr_bacon.rect.topleft = (-300, 0)
            spr_vcm02.rect.topleft = (0, 0)
        elif id == 3:
            self.set_fg_spr(spr_crowd)
            self.bg_image = pygame.transform.scale(pygame.image.load("images/bg_out.png"),
                                                   (screen.get_width(), screen.get_height()))
        elif id == 4:
            self.set_fg_spr(spr_sup)
            self.bg_image = pygame.transform.scale(pygame.image.load("images/bg_out.png"),
                                                   (screen.get_width(), screen.get_height()))

    def _save_to_slot(self, save_slot):
        save_data = dict()
        save_data['name'] = self.chr_name
        save_data['node_index'] = self.current_node.index
        save_data['bg_id'] = self.bg_id
        save_data['data'] = self.data_dict
        save_data['timestamp'] = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime())
        game_save(save_data, save_slot)
        self.alert("保存成功。")

    def save(self):
        if self.save_slot == -1:
            num_slots = 5
            for save_slot in range(1, num_slots + 1):
                save_data = game_load(save_slot)
                if save_data is None:
                    # 找到可用的存档槽
                    self._save_to_slot(save_slot)
                    return
            # 如果所有槽位都已使用，可以选择覆盖最早的存档
            earliest_slot = 1
            earliest_timestamp = float('inf')
            for save_slot in range(1, num_slots + 1):
                save_data = game_load(save_slot)
                if save_data:
                    timestamp = time.mktime(time.strptime(save_data['timestamp'], "%Y-%m-%d %H:%M:%S"))
                    if timestamp < earliest_timestamp:
                        earliest_timestamp = timestamp
                        earliest_slot = save_slot
            self._save_to_slot(earliest_slot)
        else:
            self._save_to_slot(self.save_slot)

    def load(self, save_slot):
        self.save_slot = save_slot
        save_data = game_load(save_slot)
        if save_data:
            index = save_data['node_index']
            self.chr_name = save_data['name']
            self.set_bg(save_data['bg_id'])
            self.data_dict = save_data['data']
            try:
                #print(f"Loading node index {index}")
                self.current_node = node_list[index]
            except IndexError:
                #print(f"IndexError: node index {index} out of range")
                raise IndexError("node index out of range")
            if hasattr(self.current_node.text, "__call__"):
                self.current_node.text = self.current_node.text()
        self.menu_shown = False
        self.text_hidden = False
        self.animation_progress = self.current_node.text.find("\n")
        self.set_main_buttons()

    def set_main_buttons(self):
        if not self.text_hidden and isinstance(self.current_node, ChoiceNode):
            self.active_buttons = [self.current_node.button(self, i) for i in range(len(self.current_node.nodes))]
        else:
            self.active_buttons = []

    def check_additional_boxes(self):
        if not self.text_hidden:
            if isinstance(self.current_node, InputNode):
                self.additional_boxes = [self.current_node.box]
            else:
                self.additional_boxes = []
        else:
            self.additional_boxes = []

    def set_chr_name(self, name):
        if len(name) > 0:
            self.chr_name = name
            return True
        return False
    def return_to_game(self):
        self.text_hidden = False
        self.set_main_buttons()
        self.menu_shown = False

    def set_data(self, key, value):
        self.data_dict[key] = value

    def handle_event(self, event):
        if game_basic.Scene.handle_event(self, event):
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.text_hidden = not self.text_hidden
                if self.menu_shown:
                    self.set_main_buttons()
                else:
                    self.active_buttons = self.menu.buttons
                self.menu_shown = not self.menu_shown
            if event.key == pygame.K_BACKSPACE:
                if isinstance(self.current_node, InputNode) and len(self.current_node.input_text) > 0:
                    self.current_node.input_text = self.current_node.input_text[:-1]
                    self.current_node.update_image()
            if event.key == pygame.K_RETURN:
                if isinstance(self.current_node, InputNode):
                    if not self.current_node.out_func(self.current_node.input_text):
                        self.alert("输入不合法", "请重新输入")
                    else:
                        self.set_main_buttons()
                        self.current_node = self.current_node.next
                        if hasattr(self.current_node.text, "__call__"):
                            self.current_node.text = self.current_node.text()
                        self.animation_progress = self.current_node.text.find("\n")
                elif isinstance(self.current_node, CutsceneNode):
                    if self.animation_progress < len(self.current_node.text):
                        self.animation_progress = len(self.current_node.text)
                    else:
                        self.current_node.side_effect()
                        self.current_node = self.current_node.next
                        if hasattr(self.current_node.text, "__call__"):
                            self.current_node.text = self.current_node.text()
                        self.animation_progress = self.current_node.text.find("\n")
                        self.set_main_buttons()
        if event.type == pygame.TEXTINPUT:
            if isinstance(self.current_node, InputNode):
                self.current_node.input_text += event.text
                self.current_node.update_image()

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if hasattr(self.current_node.text, "__call__"):
                self.current_node.text = self.current_node.text()
            for button in self.active_buttons:
                button.mouse_down_callback(event.pos)
            if not self.text_hidden:
                if hasattr(self.current_node.text, "__call__"):
                    self.current_node.text = self.current_node.text()
                if self.animation_progress < len(self.current_node.text):
                    self.animation_progress = len(self.current_node.text)
                elif isinstance(self.current_node, CutsceneNode):
                    self.current_node.side_effect()
                    self.current_node = self.current_node.next
                    if hasattr(self.current_node.text, "__call__"):
                        self.current_node.text = self.current_node.text()
                    self.animation_progress = self.current_node.text.find("\n")
                    self.set_main_buttons()
            if isinstance(self.current_node, InputNode):
                pygame.key.start_text_input()

        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            for button in self.active_buttons:
                button.mouse_up_callback(event.pos)

    def update(self, dt):
        keys = pygame.key.get_pressed()
        if (keys[pygame.K_LCTRL] or keys[pygame.K_RCTRL]) and isinstance(self.current_node, CutsceneNode):
            self.current_node.side_effect()
            self.current_node = self.current_node.next
            if hasattr(self.current_node.text, "__call__"):
                self.current_node.text = self.current_node.text()
            self.animation_progress = len(self.current_node.text)
            for a in self.animations:
                a.func(a.end)
            self.animations.clear()
            self.set_main_buttons()
        CommonScene.timer += dt
        self.check_additional_boxes()
        game_basic.Scene.update(self, dt)
        self.text_box.update(dt)
        for button in self.active_buttons:
            button.update(dt)
        self.menu.update(dt)
        for box in self.additional_boxes:
            box.update(dt)
        self.fg_sprites.update(dt)
        i = 0
        while i < len(self.animations):
            while i < len(self.animations) and self.animations[i].update(dt):
                self.animations.pop(i)
            i += 1

        self.set_text(self.current_node.text, int(self.animation_progress))
        if self.animation_progress < len(self.current_node.text):
            if int(self.animation_progress) < int(self.animation_progress + dt * self.animation_speed) and not pygame.mixer.get_busy():
                talk_sound_default.play()
            self.animation_progress += dt * self.animation_speed

    def set_text(self, text, index): # 显示文字不是性能瓶颈，初始化字体是。
        if hasattr(text, "__call__"):
            text = text()
        text = text[:index]
        lines = text.split("\n")
        self.text_box.image.fill((0, 0, 0, 128))
        for i in range(len(lines)):
            text_image = self.font.render(lines[i], True, "white")
            text_rect = text_image.get_rect()
            text_rect.topleft = (CommonScene.padding, CommonScene.padding + i * text_rect.height)
            self.text_box.image.blit(text_image, text_rect)

    def set_fg_spr(self, *spr):
        self.fg_sprites.empty()
        for s in spr:
            s.add(self.fg_sprites)


    def draw(self):
        screen.fill("black")
        screen.blit(self.bg_image, (0, 0))
        self.fg_sprites.draw(screen)

        if not self.text_hidden:
            self.text_box.draw()
            for button in self.active_buttons:
                button.draw()
            for box in self.additional_boxes:
                box.draw()
        if self.menu_shown:
            self.menu.draw()
        game_basic.Scene.draw(self)

main_scene = CommonScene(None)
true_start_scene = None
load_return_scene = start_scene
set_scene = lambda _: None
def set_load_return_scene(_scene):
    global load_return_scene
    load_return_scene = _scene

def start_callback():
    set_scene(true_start_scene)
    set_load_return_scene(main_scene)

start_scene.buttons[0].callback = start_callback
start_scene.buttons[1].callback = open_save_menu

class SaveMenuScene(game_basic.Scene):
    def __init__(self):
        game_basic.Scene.__init__(self)
        self.bg_image = pygame.Surface((screen.get_width(), screen.get_height()))
        self.bg_image.fill("grey21")
        self.font = pygame.font.Font(text_font, 18)
        self.buttons = []
        self.timer = 0
        num_slots = 5  # 假设最多有5个存档槽
        for i in range(num_slots):
            save_data = game_load(i + 1)
            if save_data:
                name = save_data.get('name', '未知')
                timestamp = save_data.get('timestamp', '未知')
                button_text = f"存档{i + 1} - 名称: {name} - 时间: {timestamp}"
            else:
                button_text = f"存档{i + 1} - 未使用"

            button = Button((0, 0), (600, 50), "cyan", button_text, lambda slot=i + 1: self.load_and_set_scene(slot),
                            border_step=10)
            button.rect.center = (screen.get_width() // 2, screen.get_height() // 2 + (i - num_slots // 2) * 60)
            button.text_image = self.font.render(button_text, True, "black")
            button.text_rect = button.text_image.get_rect()
            button.text_rect.center = button.rect.center
            self.buttons.append(button)

        back_button = Button((0, 0), (300, 50), "cyan", "返回", lambda: set_scene(load_return_scene),
                             border_step=10)  # 回调函数为返回到特定场景
        back_button.rect.center = (screen.get_width() // 2, screen.get_height() - 100)
        back_button.text_rect.center = (screen.get_width() // 2, screen.get_height() - 100)
        self.buttons.append(back_button)

    def unalert(self):
        main_scene.alerting = False
    def load_and_set_scene(self, save_slot):
        #print(f"Loading save slot {save_slot}")
        if game_load(save_slot):
            set_scene(main_scene)
            set_load_return_scene(main_scene)
            main_scene.load(save_slot)  # 传入 save_slot 参数
            self.unalert()
        else:
            self.alert("不能读取空存档")

    def handle_event(self, event):
        if game_basic.Scene.handle_event(self, event):
            return
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for button in self.buttons:
                button.mouse_down_callback(event.pos)
        if event.type == pygame.MOUSEBUTTONUP and event.button == 1:
            for button in self.buttons:
                button.mouse_up_callback(event.pos)

    def update(self, dt):
        self.timer += dt
        game_basic.Scene.update(self, dt)
        for button in self.buttons:
            button.update(dt)

    def draw(self):
        screen.blit(self.bg_image, (0, 0))
        for button in self.buttons:
            button.draw()
        game_basic.Scene.draw(self)
