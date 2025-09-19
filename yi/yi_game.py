from yi import basics
from yi.basics import XunKong, WuXing, LiuQin


class YiChoice:
    def __init__(self, gua: basics.FullGua, func):
        choice_names = []
        for g in (("本卦", gua.ben), ("之卦", gua.zhi)):
            choice_names.append(g[0] + "卦辞")
            for i in range(6):
                choice_names.append(g[0] + basics.pos_names[i + (0 if g[1].v_list[i] else 6)])
        self.gua = gua
        self.func = func

def zhu_xi_func(gua: basics.FullGua, choice: int) -> bool:
    if choice not in range(16):
        return False
    else:
        change_list = [gua.ben.v_list[i] ^ gua.zhi.v_list[i] for i in range(6)]
        changes = 0
        for i in range(6):
            if change_list[i]:
                changes += 1
        if changes == 0:
            return choice == 0
        elif changes == 1:
            return choice == 1 + change_list.index(True)
        elif changes == 2:
            change_list[change_list.index(True)] = False
            return choice == 1 + change_list.index(True)
        elif changes == 3:
            if change_list[0]:
                return choice == 7
            else:
                return choice == 0
        elif changes == 4 or changes == 5:
            return choice == 8 + change_list.index(False)
        elif gua.ben.value == 0:
            return choice == 15
        elif gua.ben.value == 0b111111:
            return choice == 14
        else:
            return choice == 7

def yi_yin_func(gua: basics.FullGua, choice: int) -> bool:
    if choice not in range(16):
        return False
    else:
        change_list = [gua.ben.v_list[i] ^ gua.zhi.v_list[i] for i in range(6)]
        changes = 0
        for i in range(6):
            if change_list[i]:
                changes += 1
        if changes == 0:
            return choice == 0
        elif changes == 1:
            return choice == 1 + change_list.index(True)
        elif changes == 2:
            index1 = change_list.index(True)
            change_list[index1] = False
            index2 = change_list.index(True)
            if gua.ben.v_list[index1] == gua.ben.v_list[index2]:
                return choice == 1 + index2
            else:
                return choice == 1 + (index1 if gua.ben.v_list[index2] else index2)
        elif changes == 3:
            change_list[change_list.index(True)] = False
            return choice == 1 + change_list.index(True)
        elif changes == 4 or changes == 5:
            return choice == 1 + change_list.index(False)
        elif gua.ben.value == 0:
            return choice == 15
        elif gua.ben.value == 0b111111:
            return choice == 14
        else:
            return choice == 7

class GuaObj:
    def __init__(self, name: str, di_zhi: basics.DiZhi):
        self.name = name
        self.di_zhi = di_zhi
        self.wu_xing = di_zhi.wu_xing()

class YueObj(GuaObj):
    def __init__(self, di_zhi: basics.DiZhi):
        GuaObj.__init__(self, "月建", di_zhi)

class RiObj(GuaObj):
    def __init__(self, gan_zhi: basics.GanZhi):
        GuaObj.__init__(self, "日建", gan_zhi.di_zhi)
        self.xun_kong = basics.XunKong(gan_zhi.xun_kong())
        self.gan_zhi = gan_zhi

class YaoObj:
    def __init__(self, yao: basics.Yao, pos: int, shi_ying: basics.ShiYing, di_zhi: basics.DiZhi, ben_wx: basics.WuXing):
        self.yao = yao
        self.shi_ying = shi_ying
        self.pos = pos
        self.name = basics.pos_names[pos + (0 if yao.value % 2 == 1 else 6)]
        self.di_zhi = di_zhi
        self.wu_xing = di_zhi.wu_xing()
        self.liu_qin = basics.liu_qin(ben_wx, self.wu_xing)

class BianYaoObj(GuaObj):
    def __init__(self, yin_yang: bool, pos: int, di_zhi: basics.DiZhi, ben_wx: basics.WuXing):
        GuaObj.__init__(self, "变爻" + basics.pos_names[pos + (0 if yin_yang else 6)], di_zhi)
        self.liu_qin = basics.liu_qin(ben_wx, self.wu_xing)
        self.pos = pos

class Explanation:
    def __init__(self, text: str, confidence: int):
        self.text = text
        self.confidence = confidence

class LinkObj:
    def __init__(self, name, explanation, reverse = False, parent = None):
        self.name = name
        self.explanation = explanation
        self.reverse = reverse
        self.parent = parent

class RealObj:
    def __init__(self, name):
        self.name = name

def unknown_str(names: list) -> str:
    res = "嗯..."
    if len(names) == 1:
        res = names[0] + "自己，" + res
    elif len(names) >= 4:
        res = "这个，呃……"
    elif len(names) > 1:
        name_list = list(names)
        for i in range(len(name_list)):
            name_list[i] += "、"
        name_list[-1] = name_list[-1][:-1] + "，"
        name_list[-2] = name_list[-2][:-1] + "和"
        name_list.reverse()
        for i in name_list:
            res = i + res
    return res

def set_parent(data_obj, parent_obj):
    data_obj.parent = parent_obj

def parented_name(data_obj):
    try:
        return data_obj.parent.name + "的" + data_obj.name
    except AttributeError:
        if isinstance(data_obj, RealObj):
            return data_obj.name
        return "这个" + data_obj.name

def link_represent(data: list):
    if len(data) != 2:
        return None
    if isinstance(data[0], RealObj) and (isinstance(data[1], basics.LiuQin) or isinstance(data[1], basics.ShiYing)):
        return LinkObj("代表", parented_name(data[1]) + "代表" + data[0].name + "。", True, data)
    elif isinstance(data[1], RealObj) and (isinstance(data[0], basics.LiuQin) or isinstance(data[0], basics.ShiYing)):
        return LinkObj("代表", parented_name(data[0]) + "代表" + data[1].name + "。", False, data)
    return None

def link_shi_ying(data: list):
    if len(data) != 2:
        return None
    if isinstance(data[0], basics.ShiYing) and isinstance(data[1], basics.LiuQin):
        try:
            if data[1].parent.name == data[0].parent.name:
                if data[0].value == 1:
                    return LinkObj("持", data[1].parent.name + data[1].name + "持世。", True, data)
                elif data[0].value == -1:
                    return LinkObj("临", data[1].parent.name + "应临" + data[1].name + "。", True, data)
        except AttributeError:
            pass
    if isinstance(data[0], basics.LiuQin) and isinstance(data[1], basics.ShiYing):
        try:
            if data[0].parent.name == data[1].parent.name:
                if data[1].value == 1:
                    return LinkObj("持", data[0].parent.name + data[0].name + "持世。", False, data)
                elif data[1].value == -1:
                    return LinkObj("临", data[0].parent.name + "应临" + data[0].name + "。", False, data)
        except AttributeError:
            pass
    return None

def link_active(data: list):
    if len(data) != 1:
        return None
    if isinstance(data[0], basics.Yao):
        if data[0].value < 2:
            return LinkObj("静", parented_name(data[0]) + "不动。", False, data)
        else:
            return LinkObj("动", parented_name(data[0]) + "发动。", False, data)
    return None

def basic_relation_func(data: list, type_, relation_str: str, func, reverse_sensitive = False):
    if len(data) != 2:
        return None
    if isinstance(data[0], type_) and isinstance(data[1], type_):
        parent = data.copy()
        if reverse_sensitive:
            if func(data[0], data[1]):
                return LinkObj(relation_str, parented_name(data[0]) + relation_str + parented_name(data[1]) + "。", False, parent)
            elif func(data[1], data[0]):
                return LinkObj(relation_str, parented_name(data[1]) + relation_str + parented_name(data[0]) + "。", True, parent)
        else:
            if func(data[0], data[1]):
                return LinkObj(relation_str, parented_name(data[0]) + "和" + parented_name(data[1]) + "相" + relation_str + "。", False, parent)
    return None

link_sheng = lambda data: basic_relation_func(data, basics.WuXing, "生", basics.WuXing.sheng, True)
link_ke = lambda data: basic_relation_func(data, basics.WuXing, "克", basics.WuXing.ke, True)
link_help = lambda data: basic_relation_func(data, basics.WuXing, "帮扶", lambda a, b: a.value == b.value)
link_he = lambda data: basic_relation_func(data, basics.DiZhi, "合", basics.DiZhi.liu_he)
link_chong = lambda data: basic_relation_func(data, basics.DiZhi, "冲", basics.DiZhi.liu_chong)
link_hai = lambda data: basic_relation_func(data, basics.DiZhi, "害", basics.DiZhi.liu_hai)
def link_xing(data: list):
    if len(data) == 1:
        if isinstance(data[0], basics.DiZhi) and data[0].san_xing(data[0]):
            return LinkObj("刑", parented_name(data[0]) + "自刑。", False, data)
    elif len(data) == 2:
        return basic_relation_func(data, basics.DiZhi, "刑", basics.DiZhi.san_xing, True)
def link_san_he(data: list):
    if len(data) != 3:
        return None
    try:
        res_obj = basics.san_he(*data)
        if res_obj:
            res_link = LinkObj(res_obj.name + "局", parented_name(data[0]) + "、" + parented_name(data[1]) + "、" + parented_name(data[2]) + "合成" + res_obj.name + "局。", False, data)
            return res_link
    except AttributeError:
        pass
    return None

wx_rules = [link_sheng, link_ke, link_help]
def link_wx(data: list):
    data = data.copy()
    for i in range(len(data)):
        if isinstance(data[i], LinkObj) and data[i].name[-1] == "局":
            val_obj = basics.WuXing(["木", "火", "土", "金", "水"].index(data[i].name[0]))
            set_parent(val_obj, data[i])
            data[i] = val_obj
    for rule in wx_rules:
        res = rule(data)
        if res is not None:
            return res
    return None

def link_xun_kong(data: list):
    if len(data) != 2:
        return None
    if isinstance(data[1], basics.DiZhi) and isinstance(data[0], XunKong):
        return link_xun_kong(data[::-1])
    if isinstance(data[0], basics.DiZhi) and isinstance(data[1], XunKong):
        if data[0].value in [i.value for i in data[1].value]:
            return LinkObj("旬空", parented_name(data[0]) + "旬空。", False, data)
        else:
            return LinkObj("不空", parented_name(data[0]) + "不空。", False, data)
    return None

def link_chang_sheng(data: list):
    if len(data) != 2:
        return None
    if isinstance(data[1], basics.WuXing) and isinstance(data[0], basics.DiZhi):
        return link_chang_sheng(data[::-1])
    if isinstance(data[0], basics.WuXing) and isinstance(data[1], basics.DiZhi):
        if not isinstance(data[1].parent, RiObj):
            return None
        try:
            res_obj = basics.ChangSheng(data[0], data[1])
            if res_obj.name == "墓":
                return LinkObj(res_obj.name, parented_name(data[0]) + "入日墓。", False, data)
            return LinkObj(res_obj.name, parented_name(data[0]) + res_obj.name + "于日辰。", False, data)
        except AttributeError:
            pass
    return None

def link_month(data: list):
    if len(data) != 1:
        return None
    data_obj = data[0]
    try:
        if not isinstance(data_obj, LinkObj) or not isinstance(data_obj.parent, list) or len(data_obj.parent) != 2:
            return None
        if isinstance(data_obj.parent[1].parent, YueObj):
            data_obj.parent.reverse()
            data_obj.reverse = not data_obj.reverse
        if isinstance(data_obj.parent[0].parent, YueObj):
            obj_name = parented_name(data_obj.parent[1])
            if data_obj.name == "冲":
                return LinkObj("月破", obj_name + "为月破。", False, data)
            elif data_obj.name == "帮扶":
                return LinkObj("旺相", obj_name + "旺相。", False, data)
            elif data_obj.name == "生":
                if data_obj.reverse:
                    return LinkObj("休囚", obj_name + "休囚。", False, data)
                return LinkObj("旺相", obj_name + "旺相。", False, data)
            elif data_obj.parent[0].parent.wu_xing.value == basics.WuXing.tu:
                month_zhi_val = data_obj.parent[0].parent.di_zhi.value
                if basics.DiZhi((month_zhi_val + 11) % 12).wu_xing().name == data_obj.parent[1].name:
                    return LinkObj("有气", obj_name + "仍有余气。", False, data)
                else:
                    return LinkObj("休囚", obj_name + "休囚。", False, data)
            elif data_obj.name == "克":
                return LinkObj("休囚", obj_name + "休囚。", False, data)
    except AttributeError:
        return None
    return None

rs_list = ["生", "克", "刑"]
ru_list = ["合", "冲", "害"]
def link_tan_wang(data: list):
    if len(data) != 2 or not isinstance(data[0], LinkObj) or not isinstance(data[1], LinkObj):
        return None
    l = rs_list + ru_list
    if data[0].name not in l or data[1].name not in l:
        return None
    try:
        if not len(data[0].parent) == 2 or not len(data[1].parent) == 2:
            return None
    except AttributeError:
        return None

    for i in data:
        if i.reverse:
            i.parent.reverse()
            i.reverse = False
    try:
        node_names = [i.name for i in data]
        if node_names[0] == node_names[1]:
            node_names[0] = "此" + node_names[0]
            node_names[1] = "彼" + node_names[1]
        subject = lambda i, j: data[i].parent[j].parent if hasattr(data[i].parent[j], "parent") else None
        subject1 = [subject(0, 0)] if data[0].name in rs_list else [subject(0, 0), subject(0, 1)]
        subject2 = [subject(1, 0)] if data[1].name in rs_list else [subject(1, 0), subject(1, 1)]
        for i in subject1:
            for j in subject2:
                if i == j:
                    return LinkObj("贪忘", f"{i.name}的{i.di_zhi.name}{i.wu_xing.name}贪{node_names[0]}而忘{node_names[1]}。", False, data)
    except AttributeError:
        return None

    return None

def link_turnaround(data: list):
    if len(data) != 1 or not isinstance(data[0], LinkObj) or data[0].name not in rs_list + ru_list:
        return None
    try:
        if not len(data[0].parent) == 2:
            return None
        if data[0].parent[0].parent.pos != data[0].parent[1].parent.pos:
            return None
        if data[0].reverse:
            data[0].parent.reverse()
            data[0].reverse = False
        if data[0].name in rs_list:
            if isinstance(data[0].parent[1].parent, YaoObj) and isinstance(data[0].parent[0].parent, BianYaoObj):
                return LinkObj("回头", f"{data[0].parent[1].parent.name}这里是一个回头{data[0].name}。")
        elif data[0].name in ru_list:
            if isinstance(data[0].parent[1].parent, BianYaoObj):
                data[0].parent.reverse()
            if isinstance(data[0].parent[1].parent, YaoObj) and isinstance(data[0].parent[0].parent, BianYaoObj):
                return LinkObj("回头", f"{data[0].parent[1].parent.name}这里是一个回头{data[0].name}。")
    except AttributeError:
        return None


dz_rules = [link_he, link_chong, link_hai, link_xing]
all_rules = [link_wx, link_he, link_chong, link_hai, link_xing, link_san_he, link_active, link_shi_ying, link_month, link_xun_kong, link_chang_sheng, link_tan_wang, link_represent, link_turnaround]

def link_smart(data: list, rules: list):
    for rule in rules:
        res = rule(data)
        if res is not None:
            return res
    return LinkObj("不明", unknown_str([parented_name(i) for i in data]), False)

class FullGuaObj:
    def __init__(self, full_gua: basics.FullGua, real_world_obj_names = None):
        if real_world_obj_names is None:
            real_world_obj_names = []
        yao_temp = lambda b, z: (2 if b ^ z else 0) + (1 if b else 0)
        sy_temp = lambda i: 1 if i == full_gua.ben.shi_pos() else (-1 if i == (full_gua.ben.shi_pos() + 3) % 6 else 0)
        self.ben_list = [YaoObj(basics.Yao(yao_temp(full_gua.ben.v_list[i], full_gua.zhi.v_list[i])), i, basics.ShiYing(sy_temp(i)), full_gua.ben.zhi(i), full_gua.ben.gong().wu_xing()) for i in range(6)]
        self.bian_list = [(BianYaoObj(full_gua.zhi.v_list[i], i, full_gua.zhi.zhi(i), full_gua.ben.gong().wu_xing()) if full_gua.ben.v_list[i] ^ full_gua.zhi.v_list[i] else None) for i in range(6)]
        self.ri = RiObj(full_gua.day)
        self.yue = YueObj(full_gua.month)
        self.real_world_obj_names = real_world_obj_names

