from yi import yi_game
from yi import basics
from yi import game_basic
import random, math
import numpy as np

from yi.game_basic import screen

pygame = game_basic.pygame
zengshan_sprites = pygame.sprite.Group()
zengshan_relation_sprites = pygame.sprite.Group()

font_size_init = 30
explanation_font = pygame.font.Font("fonts/江西拙楷2.0.ttf", 30)
ch_font = pygame.font.Font(game_basic.node_font, 30)

select_buffer = []

debug = False

class LinkNode(game_basic.DampObj):
    def __init__(self, data_obj, pos = (0, 0)):
        game_basic.DampObj.__init__(self, data_obj.name, pos)
        self.data_obj = data_obj
    def update(self):
        self.update_pos(game_basic.Scene.dt)

class Selectable(game_basic.BasicTextObj):
    def __init__(self, data_obj, pos = (0, 0)):
        game_basic.BasicTextObj.__init__(self, data_obj.name, pos)
        self.data_obj = data_obj
        self.selected = False
    def check_select(self):
        if ZengShanScene.mouse_down and self.rect.collidepoint(pygame.mouse.get_pos()):
            if not self.selected:
                self.image = self.font.render(self.text, True, "black", "grey")
                select_buffer.append(self)
            else:
                self.image = self.font.render(self.text, True, "black", "cyan")
                select_buffer.remove(self)
            self.selected = not self.selected

class SelectableLinkNode(LinkNode, Selectable):
    def __init__(self, data_obj, pos = (0, 0)):
        LinkNode.__init__(self, data_obj, pos)
        self.selected = False
    def update(self):
        self.check_select()
        self.update_pos(game_basic.Scene.dt)

balance = 90
force = lambda x: -1000 - balance / x if x < balance else x * 10 - balance
force_scatter = lambda x: -300000 * x ** -2
def drag(a, b):
    d_ = math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2)
    fx = force(d_) * (b.x - a.x) / d_
    fy = force(d_) * (b.y - a.y) / d_
    a.apply((fx, fy), game_basic.Scene.dt)
    b.apply((-fx, -fy), game_basic.Scene.dt)

def scatter(a, b):
    d_ = math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2)
    while d_ == 0:
        a.x += random.random()
        a.y += random.random()
        d_ = math.sqrt((a.x - b.x) ** 2 + (a.y - b.y) ** 2)
    while pygame.sprite.collide_rect(a, b):
        a.f_move((a.x - b.x) / d_, (a.y - b.y) / d_)
        b.f_move((b.x - a.x) / d_, (b.y - a.y) / d_)
        if a.rect.center[0] == int(a.x) and a.rect.center[1] == int(a.y) and b.rect.center[0] == int(b.x) and b.rect.center[1] == int(b.y):
            if isinstance(a, MiddleNode):
                b.f_move((b.x - a.x) / d_, (b.y - a.y) / d_)
            else:
                a.f_move((a.x - b.x) / d_, (a.y - b.y) / d_)
        a.rect.center = (int(a.x), int(a.y))
        b.rect.center = (int(b.x), int(b.y))

def collide(a, b):
    scatter(a, b)
    m_reduced = a.mass * b.mass / (a.mass + b.mass)
    px = 2 * m_reduced * (a.vx - b.vx)
    py = 2 * m_reduced * (a.vy - b.vy)
    a.apply((-px, -py), 1)
    b.apply((px, py), 1)


class RelationNode(LinkNode):
    l = 60
    def __init__(self, data_obj: yi_game.LinkObj, *nodes):
        self.ring = True
        if len(nodes) == 1:
            ang = random.random() * math.pi * 2
            pos = (nodes[0].rect.centerx + math.cos(ang) * self.l, nodes[0].rect.centery + math.sin(ang) * self.l)
        else:
            pos = (sum([i.rect.centerx for i in nodes]) / len(nodes), sum([i.rect.centery for i in nodes]) / len(nodes))
        LinkNode.__init__(self, data_obj, pos)
        self.nodes = nodes
        self.add(zengshan_relation_sprites)
    def update(self):
        if len(self.nodes) == 1:
            drag(self, self.nodes[0])
        elif self.ring:
            for i in range(len(self.nodes)):
                drag(self, self.nodes[i])
                drag(self.nodes[i - 1], self.nodes[i])
        else:
            for i in range(len(self.nodes)):
                drag(self, self.nodes[i])
        self.update_pos(game_basic.Scene.dt)
    def reset_pos(self, x, y):
        self.x = x
        self.y = y
        self.rect.center = (int(x), int(y))
        self.vx = 0
        self.vy = 0
        for i in range(len(self.nodes)):
            self.nodes[i].vx = 0
            self.nodes[i].vy = 0
            self.nodes[i].x = x + math.cos(i * math.pi * 2 / len(self.nodes)) * self.l
            self.nodes[i].y = y + math.sin(i * math.pi * 2 / len(self.nodes)) * self.l
            self.nodes[i].rect.center = (int(self.nodes[i].x), int(self.nodes[i].y))

class MiddleNode(Selectable):
    def __init__(self, data_obj: yi_game.LinkObj, node_l, node_r):
        super().__init__(data_obj, ((node_l.rect.centerx + node_r.rect.centerx) / 2, (node_l.rect.centery + node_r.rect.centery) / 2))
        self.node_l = node_l
        self.node_r = node_r
        self.mass = node_l.mass + node_r.mass
        self.x = (node_l.x + node_r.x) / 2
        self.y = (node_l.x + node_r.x) / 2
        self.vx = (node_l.vx + node_r.vx) / 2
        self.vy = (node_l.vy + node_r.vy) / 2
        self.add(zengshan_relation_sprites)
    def apply(self, f, t):
        f = tuple(i / 2 for i in f)
        self.node_l.apply(f, t)
        self.node_r.apply(f, t)
    def f_move(self, x, y):
        self.node_l.f_move(x, y)
        self.node_r.f_move(x, y)
        self.x = (self.node_l.x + self.node_r.x) / 2
        self.y = (self.node_l.y + self.node_r.y) / 2
        self.rect.center = (int(self.x), int(self.y))
    def update(self):
        drag(self, self.node_l)
        drag(self, self.node_r)
        if pygame.sprite.collide_rect(self, self.node_l) or pygame.sprite.collide_rect(self, self.node_r):
            scatter(self.node_l, self.node_r)
        self.x = (self.node_l.x + self.node_r.x) / 2
        self.y = (self.node_l.y + self.node_r.y) / 2
        self.vx = (self.node_l.vx + self.node_r.vx) / 2
        self.vy = (self.node_l.vy + self.node_r.vy) / 2
        self.check_select()
        self.rect.center = (int(self.x), int(self.y))

class SelectableRelationNode(RelationNode, Selectable):
    def __init__(self, data_obj, *nodes):
        RelationNode.__init__(self, data_obj, *nodes)
        self.selected = False
    def update(self):
        RelationNode.update(self)
        self.check_select()

class ParentedSLN(SelectableLinkNode):
    def __init__(self, data_obj, pos, parent):
        SelectableLinkNode.__init__(self, data_obj, pos)
        self.parent = parent

class CompiledNode(RelationNode):
    def __init__(self, node_struct, pos = (0, 0), mode = "full"):
        self.gua_obj = node_struct
        obj_list = []
        if mode == "simple":
            obj_list = [node_struct.wu_xing]
            if hasattr(node_struct, "shi_ying") and node_struct.shi_ying.value == 1:
                obj_list.append(node_struct.shi_ying)
        elif mode == "full":
            if isinstance(node_struct, yi_game.YaoObj):
                obj_list = [node_struct.liu_qin, node_struct.di_zhi, node_struct.wu_xing, node_struct.yao, node_struct.shi_ying]
                if obj_list[-1].value == 0:
                    obj_list.pop()
            elif isinstance(node_struct, yi_game.BianYaoObj):
                obj_list = [node_struct.liu_qin, node_struct.di_zhi, node_struct.wu_xing]
            elif isinstance(node_struct, yi_game.YueObj):
                obj_list = [node_struct.di_zhi, node_struct.wu_xing]
            elif isinstance(node_struct, yi_game.RiObj):
                obj_list = [node_struct.di_zhi, node_struct.wu_xing, node_struct.xun_kong]
        else:
            raise ValueError("Invalid mode")
        for i in obj_list:
            yi_game.set_parent(i, self.gua_obj)
        l = balance
        ang = math.pi * 2 / len(obj_list)
        spr_list = [ParentedSLN(obj_list[i], (pos[0] + math.cos(i * ang) * l, pos[1] + math.sin(i * ang) * l), self) for i in range(len(obj_list))]
        for i in spr_list:
            i.add(zengshan_sprites)
        RelationNode.__init__(self, yi_game.link_smart([], []), *tuple(spr_list))
        self.ring = False
        self.data_obj = self.gua_obj #历史遗留问题 (-_-`||)
        self.name = node_struct.name
        game_basic.BasicTextObj.__init__(self, self.name, pos)
        self.set_bg_color("brown")

randpos = lambda: (random.randrange(1, screen.get_width() - 2), random.randrange(1, screen.get_height() - 2))
pos_func = lambda i, shift = 0, ang = 0: ((i % 5) * screen.get_width() / 5 + screen.get_width() / 10 + shift * math.cos(ang), (i // 5) * screen.get_height() / 3 + screen.get_height() / 6 + shift * math.sin(ang))
current_obj = yi_game.FullGuaObj(basics.FullGua(basics.Gua64(random.randrange(0, 64)), basics.Gua64(random.randrange(0, 64)), basics.DiZhi(random.randrange(0, 12)), basics.GanZhi(random.randrange(0, 60))))

def init_gua_link_nodes(full_gua_obj: yi_game.FullGuaObj, mode = "full"):
    global current_obj
    current_obj = full_gua_obj
    for s in zengshan_sprites:
        s.kill()
    text_list.clear()
    select_buffer.clear()
    count = 0
    for i in full_gua_obj.ben_list:
        CompiledNode(i, pos_func(count), mode).add(zengshan_sprites)
        count += 1
    for i in full_gua_obj.bian_list:
        if i:
            CompiledNode(i, pos_func(count), mode).add(zengshan_sprites)
            count += 1
    CompiledNode(full_gua_obj.ri, pos_func(count), mode).add(zengshan_sprites)
    count += 1
    CompiledNode(full_gua_obj.yue, pos_func(count), mode).add(zengshan_sprites)
    count += 1
    ang = 0
    for i in full_gua_obj.real_world_obj_names:
        SelectableLinkNode(yi_game.RealObj(i), pos_func(count, 10, ang)).add(zengshan_sprites)
        ang += math.pi * 2 / len(full_gua_obj.real_world_obj_names)
    analyze()


def link():
    if len(select_buffer) == 0:
        return
    for i in select_buffer:
        i.image = ch_font.render(i.text, True, "black", "cyan")
        i.selected = False
    data_list = [i.data_obj for i in select_buffer]
    for i in zengshan_relation_sprites.sprites():
        try:
            if i.data_obj.parent == data_list or i.data_obj.parent == data_list[::-1]:
                select_buffer.clear()
                return
        except AttributeError:
            pass
    link_data_obj = yi_game.link_smart([i.data_obj for i in select_buffer], yi_game.all_rules)
    text_list.append(link_data_obj.explanation)
    if len(select_buffer) == 2:
        MiddleNode(link_data_obj, select_buffer[0], select_buffer[1]).add(zengshan_sprites)
    else:
        SelectableRelationNode(link_data_obj, *tuple(select_buffer)).add(zengshan_sprites)
    select_buffer.clear()

def shake_border(spr):
    shake_amp = 1
    shake_point = lambda point: (point[0] + random.randint(-shake_amp, shake_amp), point[1] + random.randint(-shake_amp, shake_amp))
    spr.border_points = [shake_point(i) for i in ((-spr.rect.width / 2, -spr.rect.height / 2), (spr.rect.width / 2, -spr.rect.height / 2), (spr.rect.width / 2, spr.rect.height / 2), (-spr.rect.width / 2, spr.rect.height / 2))]

def highlight_link_spec(spr):
    pygame.draw.circle(screen, "violet", spr.rect.center, 5)
    if isinstance(spr, RelationNode):
        for j in spr.nodes:
            pygame.draw.circle(screen, "violet", j.rect.center, 5)
            pygame.draw.line(screen, "violet", spr.rect.center, j.rect.center, 6)
        if spr.ring and len(spr.nodes) > 2:
            pygame.draw.lines(screen, "violet", True, [i.rect.center for i in spr.nodes], 6)
    elif isinstance(spr, MiddleNode):
        pygame.draw.circle(screen, "violet", spr.node_l.rect.center, 5)
        pygame.draw.circle(screen, "violet", spr.node_r.rect.center, 5)
        pygame.draw.line(screen, "violet", spr.node_l.rect.center, spr.node_r.rect.center, 6)
def highlight_link(spr):
    pygame.draw.circle(screen, "violet", spr.rect.center, 5)
    if isinstance(spr, MiddleNode) or isinstance(spr, RelationNode):
        highlight_link_spec(spr)
    for j in zengshan_relation_sprites.sprites():
        if isinstance(j, RelationNode) and spr in j.nodes:
            if isinstance(j, CompiledNode):
                pygame.draw.circle(screen, "violet", j.rect.center, 5)
                pygame.draw.line(screen, "violet", j.rect.center, spr.rect.center, 6)
            else:
                highlight_link_spec(j)
        elif isinstance(j, MiddleNode) and spr in (j.node_l, j.node_r):
            highlight_link_spec(j)

num_font = pygame.font.Font(game_basic.text_font_default, 20)
def show_number(pos, number):
    num_img = num_font.render("{:.2f}".format(number), True, "white")
    num_canvas = pygame.Surface(tuple(i + 10 for i in num_img.get_size()), pygame.SRCALPHA)
    num_canvas.fill((0, 0, 0, 128))
    num_canvas.blit(num_img, (5, 5))
    screen.blit(num_canvas, pos)

relation_dict = {"生": 0, "克": 1, "刑": 1, "合": 2, "帮扶": 2, "冲": 3, "害": 3}

def analyze():
    obj_list = []
    relation_list = []
    relation_obj_list = []

    for i in zengshan_relation_sprites.sprites():
        if isinstance(i, CompiledNode):
            obj_list.append(i.gua_obj)
        elif isinstance(i, MiddleNode):
            relation_obj_list.append(i.data_obj)
        # elif isinstance(i, MiddleNode) and i.data_obj.name in relation_dict:
        #     try:
        #         if i.data_obj.reverse:
        #             i.data_obj.reverse = False
        #             i.data_obj.parent.reverse()
        #         relation_list.append([i.data_obj.parent[0].parent, i.data_obj.parent[1].parent, relation_dict[i.data_obj.name]])
        #     except AttributeError:
        #         pass
    r_list_temp = relation_obj_list.copy()
    for i in r_list_temp:
        if i.name == "贪忘":
            try:
                relation_obj_list.remove(i.parent[1])
            except ValueError:
                pass
    i = 0
    while i < len(relation_obj_list):
        if relation_obj_list[i].name in relation_dict:
            try:
                if relation_obj_list[i].reverse:
                    relation_obj_list[i].reverse = False
                    relation_obj_list[i].parent.reverse()
                relation_list.append([obj_list.index(relation_obj_list[i].parent[0].parent), obj_list.index(relation_obj_list[i].parent[1].parent), relation_dict[relation_obj_list[i].name]])
            except AttributeError:
                pass
        i += 1

    mat_arr = [[1 if i == j else 0 for i in range(len(obj_list))] for j in range(len(obj_list))]
    for i in obj_list:
        i.num = 1
    for r_sprite in zengshan_relation_sprites:
        if r_sprite.text == "旺相":
            if isinstance(r_sprite.data_obj.parent[0].parent[0].parent, yi_game.YueObj):
                r_sprite.data_obj.parent[0].parent[1].parent.num += 1
            else:
                r_sprite.data_obj.parent[0].parent[0].parent.num += 1
        elif r_sprite.text in ("休囚", "月破"):
            if isinstance(r_sprite.data_obj.parent[0].parent[0].parent, yi_game.YueObj):
                r_sprite.data_obj.parent[0].parent[1].parent.num -= 1
            else:
                r_sprite.data_obj.parent[0].parent[0].parent.num -= 1
        elif r_sprite.text == "有气":
            if isinstance(r_sprite.data_obj.parent[0].parent[0].parent, yi_game.YueObj):
                r_sprite.data_obj.parent[0].parent[1].parent.num += 0.5
            else:
                r_sprite.data_obj.parent[0].parent[0].parent.num += 0.5
        elif r_sprite.text == "动":
            r_sprite.data_obj.parent[0].parent.num += 1
        elif r_sprite.text in ("长生", "帝旺"):
            r_sprite.data_obj.parent[0].parent.num += 0.5
        elif r_sprite.text in ("墓", "绝"):
            r_sprite.data_obj.parent[0].parent.num -= 1


    b_arr = [[max(i.num, 0)] for i in obj_list]
    for i in range(len(obj_list)):
        for j in relation_list:
            if j[2] == 0 and j[1] == i:
                mat_arr[i][j[0]] -= 1
            elif j[2] == 2 and i in j[:2]:
                mat_arr[i][j[(j.index(i) + 1) % 2]] -= 1
            elif j[2] == 1 and j[1] == i:
                mat_arr[i][j[0]] += 1
            elif j[2] == 3 and i in j[:2]:
                mat_arr[i][j[(j.index(i) + 1) % 2]] += 1
    mat_arr += [[1 if i == j else 0 for i in range(len(obj_list))] for j in range(len(obj_list))]
    b_arr += b_arr
    mat = np.asmatrix(mat_arr)
    b = np.asmatrix(b_arr)
    res = np.linalg.inv(mat.T * mat) * (mat.T * b)
    for i in range(len(obj_list)):
        obj_list[i].num = float(res[i][0])

text_list = []
init_gua_link_nodes(yi_game.FullGuaObj(basics.FullGua(basics.Gua64(random.randrange(0, 64)), basics.Gua64(random.randrange(0, 64)), basics.DiZhi(random.randrange(0, 12)), basics.GanZhi(random.randrange(0, 60)))))

explanation_canvas = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
def show_explanation(text):
    explanation_canvas.fill((0, 0, 0, 128))
    bg = explanation_font.render(text, True, "white")
    rect = bg.get_rect()
    rect.center = screen.get_rect().center
    explanation_canvas.blit(bg, rect)
    screen.blit(explanation_canvas, (0, 0))


def result_dict():
    analyze()
    confidence = 0
    for i in zengshan_relation_sprites:
        if not isinstance(i, CompiledNode):
            confidence += (1 if i.text != "不明" else -1)

    res = {"confidence" : confidence}
    for i in zengshan_relation_sprites:
        if i.text == "代表":
            if i.data_obj.reverse:
                i.data_obj.reverse = False
                i.data_obj.parent.reverse()
            res[i.data_obj.parent[1].name] = i.data_obj.parent[0].parent.num
    return res


class ZengShanScene(game_basic.Scene):
    mouse_down = False
    def __init__(self, group = zengshan_sprites, esc_func = lambda: pygame.event.post(pygame.event.Event(pygame.QUIT))):
        self.esc_func = esc_func
        self.return_func = lambda x: print(x)
        self.w = screen.get_width()
        self.h = screen.get_height()
        game_basic.Scene.__init__(self, group)
        self.animation_timer = 0
        self.confirming = False
        self.tutorial_text = [["单击鼠标左键以选中/取消选中单个元素。", "单击右键以取消选中所有元素。"], ["按Enter键对所有已选中元素进行解释。", "在未选中任何元素时按Enter键以提交解释结果。"], ["按u键撤销上一次的解释。", "按r键重新起卦。"], ["将鼠标移动到棕色元素上可查看其旺衰指数。"]]
        self.tutorial_index = 0
        self.mode = "full"
        for i in zengshan_sprites.sprites():
            shake_border(i)
        analyze()
        show_number((0, 0), 0)
    def setmode(self, mode):
        self.mode = mode
    def reset(self):
        global current_obj
        current_obj = yi_game.FullGuaObj(basics.FullGua(basics.Gua64(random.randrange(0, 64)), basics.Gua64(random.randrange(0, 64)), current_obj.yue.di_zhi, current_obj.ri.gan_zhi), current_obj.real_world_obj_names)
        init_gua_link_nodes(current_obj, self.mode)


    def handle_event(self, event):
        if game_basic.Scene.handle_event(self, event):
            if not (event.type == pygame.KEYDOWN and event.key == pygame.K_RETURN):
                self.confirming = False
            elif self.confirming:
                self.return_func(result_dict())
                # self.esc_func()
                self.confirming = False
            return
        keys = pygame.key.get_pressed()
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            ZengShanScene.mouse_down = True
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 3:
            for i in select_buffer:
                i.image = ch_font.render(i.text, True, "black", "cyan")
                i.selected = False
            select_buffer.clear()
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.esc_func()
            elif event.key == pygame.K_RETURN:
                if len(select_buffer) == 0 and not self.confirming:
                    self.confirming = True
                    self.alert("确认提交结果吗？", "（按Enter键确认，按其他任意键取消）")

                link()
                analyze()
            elif event.key == pygame.K_u and len(text_list) > 0:
                text_list.pop()
                for i in range(len(zengshan_sprites.sprites()) - 1, -1, -1):
                    if isinstance(zengshan_sprites.sprites()[i], MiddleNode) or isinstance(zengshan_sprites.sprites()[i], RelationNode):
                        zengshan_relation_sprites.remove(zengshan_sprites.sprites()[i])
                        zengshan_sprites.remove(zengshan_sprites.sprites()[i])
                        break
                analyze()
            # elif event.key == pygame.K_h and debug:
            #     count = 0
            #     for s in zengshan_sprites.sprites():
            #         try:
            #             s.vx = 0
            #             s.vy = 0
            #         except AttributeError:
            #             pass
            #         if isinstance(s, CompiledNode):
            #             s.reset_pos(*pos_func(count))
            #             count += 1
            elif event.key == pygame.K_r:
                self.reset()
        if keys[pygame.K_n] and debug:
            if random.randint(0, 1) == 0:
                SelectableLinkNode(basics.DiZhi(random.randrange(0, 12)), randpos()).add(zengshan_sprites)
            else:
                SelectableLinkNode(basics.WuXing(random.randrange(0, 5)),randpos()).add(zengshan_sprites)
    def update(self, dt):
        if not self.alerting and self.tutorial_index < len(self.tutorial_text):
            self.alert(*self.tutorial_text[self.tutorial_index])
            self.tutorial_index += 1
        game_basic.Scene.dt = dt
        self.animation_timer += dt
        if self.animation_timer > 0.2:
            self.animation_timer = 0
            for i in zengshan_sprites.sprites():
                shake_border(i)
        game_basic.Scene.update(self, dt)
        spr_sort = list(zengshan_sprites.sprites())
        spr_sort.sort(key=lambda x: x.rect.left)
        for i in range(len(spr_sort) - 1):
            for j in range(i + 1, len(spr_sort)):
                if spr_sort[i].rect.right < spr_sort[j].rect.left:
                    break
                if pygame.sprite.collide_rect(spr_sort[i], spr_sort[j]):
                    collide(spr_sort[i], spr_sort[j])
        ZengShanScene.mouse_down = False
        speed_sum = sum([abs(i.vx) + abs(i.vy) for i in zengshan_sprites.sprites()])
        if speed_sum / len(zengshan_sprites.sprites()) > 1000:
            for i in zengshan_sprites.sprites():
                i.vx = 0
                i.vy = 0

    def draw(self):
        screen.fill("black")
        y = 0
        for i in zengshan_sprites.sprites():
            if isinstance(i, MiddleNode):
                pygame.draw.line(screen, "white", i.node_l.rect.center, i.node_r.rect.center, 5)
            elif isinstance(i, RelationNode):
                if isinstance(i, CompiledNode):
                    color = "purple"
                else:
                    color = "white"
                if i.ring:
                    try:
                        pygame.draw.lines(screen, color, True, [j.rect.center for j in i.nodes], 5)
                    except ValueError:
                        pass
                for j in i.nodes:
                    pygame.draw.line(screen, color, i.rect.center, j.rect.center, 5)
        self.group.draw(screen)
        border_width = 5
        for i in zengshan_sprites.sprites():
            try:
                draw_points = i.border_points.copy()
            except AttributeError:
                shake_border(i)
                draw_points = i.border_points.copy()
            for j in range(4):
                draw_points[j] = (draw_points[j][0] + i.rect.centerx, draw_points[j][1] + i.rect.centery)
            try:
                pygame.draw.lines(screen, "yellow3" if i.selected else "yellow", True, draw_points, border_width)
            except AttributeError:
                pygame.draw.lines(screen, "yellow", True, draw_points, border_width)
        for i in zengshan_sprites.sprites():
            if i.rect.collidepoint(pygame.mouse.get_pos()):
                highlight_link(i)
                if isinstance(i, CompiledNode):
                    show_number(pygame.mouse.get_pos(), round(i.gua_obj.num * 1000) * 0.001)
                if not isinstance(i, CompiledNode) and hasattr(i, "data_obj") and hasattr(i.data_obj, "explanation"):
                    show_explanation(i.data_obj.explanation)
        if self.alerting:
            mask = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            mask.fill((0, 0, 0, 128))
            screen.blit(mask, (0, 0))
            self.alert_box.draw()


scene = ZengShanScene(zengshan_sprites)
