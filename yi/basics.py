from yi import yi_data
class WuXing:
    mu, huo, tu, jin, shui = range(5)
    def __init__(self, value):
        self.value = value
        if value not in range(5):
            raise ValueError("WuXing value must be in range(5)")
        self.name = ["木", "火", "土", "金", "水"][value]
    def ke(self, other) -> bool:
        if not isinstance(other, WuXing):
            raise TypeError("ke() argument must be WuXing")
        return (self.value - other.value + 5) % 5 == 3
    def sheng(self, other) -> bool:
        if not isinstance(other, WuXing):
            raise TypeError("sheng() argument must be WuXing")
        return (self.value - other.value + 5) % 5 == 4

class TianGan:
    jia, yi, bing, ding, wu, ji, geng, xin, ren, gui = range(10)
    def __init__(self, value):
        self.value = value
        if value not in range(10):
            raise ValueError("TianGan value must be in range(10)")
        self.name = ["甲", "乙", "丙", "丁", "戊", "己", "庚", "辛", "壬", "癸"][value]
    def wu_xing(self) -> WuXing:
        return WuXing(self.value / 2)

class DiZhi:
    zi, chou, yin, mao, chen, si, wu, wei, shen, you, xu, hai = range(12)
    def __init__(self, value):
        self.value = value
        if value not in range(12):
            raise ValueError("DiZhi value must be in range(12)")
        self.name = ["子", "丑", "寅", "卯", "辰", "巳", "午", "未", "申", "酉", "戌", "亥"][value]
    def wu_xing(self) -> WuXing:
        return WuXing([WuXing.shui, WuXing.tu, WuXing.mu, WuXing.mu, WuXing.tu, WuXing.huo, WuXing.huo, WuXing.tu, WuXing.jin, WuXing.jin, WuXing.tu, WuXing.shui][self.value])
    def liu_he(self, other) -> bool:
        if not isinstance(other, DiZhi):
            raise TypeError("liu_he() argument must be DiZhi")
        return (self.value + other.value) % 12 == 1
    def liu_chong(self, other) -> bool:
        if not isinstance(other, DiZhi):
            raise TypeError("liu_chong() argument must be DiZhi")
        return (self.value - other.value + 12) % 12 == 6
    def san_xing(self, other) -> bool:
        if not isinstance(other, DiZhi):
            raise TypeError("san_xing() argument must be DiZhi")
        return other.value == [3, 10, 5, 0, 4, 8, 6, 1, 2, 9, 7, 11][self.value]
    def liu_hai(self, other) -> bool:
        if not isinstance(other, DiZhi):
            raise TypeError("liu_hai() argument must be DiZhi")
        return (self.value + other.value) % 12 == 7
    def jin_shen(self, other) -> bool:
        if not isinstance(other, DiZhi):
            raise TypeError("jin_shen() argument must be DiZhi")
        res = self.wu_xing() == other.wu_xing()
        if res:
            res = (other.value - self.value + 12) % 12 == 3 if self.wu_xing().value == WuXing.tu else (other.value - self.value + 12) % 12 == 1
        return res

def san_he(*args):
    v_list = [i.value for i in args]
    v_list.sort()
    try:
        res = [[3, 7, 11], [2, 6, 10], None, [1, 5, 9], [0, 4, 8]].index(v_list)
        return WuXing(res)
    except ValueError:
        return None


class ChangSheng:
    def __init__(self, first, *args):
        if len(args) == 0:
            if first not in range(12):
                raise TypeError("ChangSheng single argument must be in range(12)")
            self.value = first
        elif len(args) > 1:
            raise ValueError("ChangSheng can only have one or two arguments")
        else:
            if not isinstance(first, WuXing):
                raise TypeError("ChangSheng first argument must be WuXing")
            if not isinstance(args[0], DiZhi):
                raise TypeError("ChangSheng second argument must be DiZhi")
            self.value = (-[-1, 2, 8, 5, 8][first.value] + args[0].value + 12) % 12
        self.name = ["长生", "沐浴", "冠带", "临官", "帝旺", "衰", "病", "死", "墓", "绝", "胎", "养"][self.value]


class GanZhi:
    def __init__(self, first, *args):
        if len(args) == 0:
            if not isinstance(first, int):
                raise TypeError("GanZhi single argument must be int")
            self.value = first
            self.tian_gan = TianGan(first % 10)
            self.di_zhi = DiZhi(first % 12)
        elif len(args) > 1:
            raise ValueError("GanZhi can only have one or two arguments")
        else:
            if not isinstance(first, TianGan):
                raise TypeError("GanZhi first argument must be TianGan")
            if not isinstance(args[0], DiZhi):
                raise TypeError("GanZhi second argument must be DiZhi")
            if (first.value - args[0].value) % 2 == 1:
                raise ValueError("invalid GanZhi argument combination")
            self.tian_gan = first
            self.di_zhi = args[0]
            for i in range(5):
                self.value = args[0].value + i * 12
                if (self.value % 10) == first.value:
                    break
        self.name = self.tian_gan.name + self.di_zhi.name
    def xun_kong(self):
        return [DiZhi((self.di_zhi.value - self.tian_gan.value + 10) % 12), DiZhi((self.di_zhi.value - self.tian_gan.value + 11) % 12)]

class LiuQin:
    def __init__(self, value):
        self.value = value
        if value not in range(5):
            raise ValueError("LiuQin value must be in range(5)")
        self.name = ["兄弟", "子孙", "妻财", "官鬼", "父母"][value]

def liu_qin(base: WuXing, other: WuXing) -> LiuQin:
    return LiuQin((other.value - base.value + 5) % 5)

class BaGua:
    def __init__(self, value):
        self.value = value
        if value not in range(8):
            raise ValueError("BaGua value must be in range(8)")
        self.name = ["坤", "震", "坎", "兑", "艮", "离", "巽", "乾"][value]
        self.element = ["地", "雷", "水", "泽", "山", "火", "风", "天"][value]
        self.v_list = [False, False, False]
        for i in range(3):
            self.v_list[i] = bool((value >> i) & 1)
    def wu_xing(self) -> WuXing:
        return WuXing([WuXing.tu, WuXing.mu, WuXing.shui, WuXing.jin, WuXing.tu, WuXing.huo, WuXing.mu, WuXing.jin][self.value])
    def zhi_base(self) -> DiZhi:
        return DiZhi([DiZhi.wei, DiZhi.zi, DiZhi.yin, DiZhi.si, DiZhi.chen, DiZhi.mao, DiZhi.chou, DiZhi.zi][self.value])
    def zhi(self, pos) -> DiZhi:
        if pos not in range(6):
            raise ValueError("zhi() pos must be in range(6)")
        base_value = self.zhi_base().value
        return DiZhi(((base_value - pos * 2) % 12 + 12) % 12 if base_value % 2 == 1 else (base_value + pos * 2) % 12)

pos_names = ["初九", "九二", "九三", "九四", "九五", "上九", "初六", "六二", "六三", "六四", "六五", "上六"]

class GongPos:
    def __init__(self, value):
        if value not in range(8):
            raise ValueError("GongPos value must be in range(8)")
        self.value = [0, 1, 0b11, 0b111, 0b1111, 0b11111, 0b10111, 0b10000][value]
        self.name = ["纯卦", "初爻变", "二爻变", "三爻变", "四爻变", "五爻变", "游魂卦", "归魂卦"][value]

class Gua64:
    def __init__(self, value):
        self.value = value
        if value not in range(64):
            raise ValueError("Gua64 value must be in range(64)")
        self.inner = BaGua(value & 0b111)
        self.outer = BaGua((value >> 3) & 0b111)
        self.v_list = self.inner.v_list + self.outer.v_list
    def zhi(self, pos) -> DiZhi:
        if pos not in range(6):
            raise ValueError("zhi() pos must be in range(6)")
        return self.inner.zhi(pos) if pos < 3 else self.outer.zhi(pos)
    def gong(self) -> BaGua:
        for i in range(8):
            temp = Gua64(self.value ^ GongPos(i).value)
            if temp.inner.value == temp.outer.value:
                return temp.inner
        raise ValueError("gong() failed")
    def shi_pos(self) -> int:
        for i in range(8):
            temp = Gua64(self.value ^ GongPos(i).value)
            if temp.inner.value == temp.outer.value:
                return [5, 0, 1, 2, 3, 4, 3, 2][i]

class Yao:
    def __init__(self, value):
        self.value = value
        if value not in range(4):
            raise ValueError("Yao value must be in range(4)")
        self.name = ["少阴", "少阳", "老阴", "老阳"][value]

class ShiYing:
    def __init__(self, value):
        self.value = value
        if value not in (-1, 0, 1):
            raise ValueError("ShiYing value must be in (-1, 0, 1)")
        if value == -1:
            self.name = "应爻"
        elif value == 1:
            self.name = "世爻"

class XunKong:
    def __init__(self, value):
        self.name = value[0].name + value[1].name + "空"
        self.value = value


class FullGua:
    def __init__(self, ben: Gua64, zhi: Gua64, month: DiZhi, day: GanZhi):
        self.ben = ben
        self.zhi = zhi
        self.month = month
        self.day = day
        self.name = month.name + "月" + day.name + "日，占得" + yi_data.yi_names[yi_data.yi_order[ben.value]] + "之" + yi_data.yi_names[yi_data.yi_order[zhi.value]] + "。"
