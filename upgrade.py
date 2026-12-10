import copy
from pathlib import Path
import pygame
import tkinter as tk
from click_drink_maker_level1_5 import DRINK_RECIPES

# 설정값
START_MONEY = 0         # 시작 자금
BREW_TIME_BASE = 10.0   # 커피머신 Lv.1 기준 음료 제조 시간(초)
BASE_CAPACITY = 2       # 카운터 기본 수용 손님 수

# 가게 확장 단계별 주문 화면 배경
BACKGROUND_PATHS = [
    "images/background/order1.png",
    "images/background/order2.png",
    "images/background/order3.png",
    "images/background/order4.png",
    "images/background/order5.png",
]

EXPANSION_BG_INDEX = {
    1: 0,
    2: 1,
    3: 2,
    4: 3,
    5: 4
}
EXPANSION_BACKGROUNDS = {
    lv: BACKGROUND_PATHS[i]
    for lv, i in EXPANSION_BG_INDEX.items()
}

# 메뉴 설정 (커피머신 레벨별 해금)
SYNC_SPEC_PRICES = True
MENU_SPEC = {
    "에스프레소": {"level": 1, "price": 1000, "ingredients": ["에스프레소"]},
    "아메리카노": {"level": 1, "price": 2000, "ingredients": ["에스프레소", "물"]},
    "아이스아메리카노": {"level": 1, "price": 2000, "ingredients": ["에스프레소", "물", "얼음"]},
    "카페라떼": {"level": 2, "price": 3000, "ingredients": ["에스프레소", "우유"]},
    "바닐라라떼": {"level": 2, "price": 3500, "ingredients": ["에스프레소", "우유", "바닐라시럽"]},
    "에이드": {"level": 3, "price": 4000, "ingredients": ["탄산수", "과일시럽", "얼음"]},
    "스무디": {"level": 4, "price": 5000, "ingredients": ["우유", "과일시럽", "얼음"]},
    "밀크티": {"level": 5, "price": 6000, "ingredients": ["홍차", "우유"]},
    "펄밀크티": {"level": 5, "price": 7000, "ingredients": ["홍차", "우유", "펄"]},
}
OTHER_UNLOCK_LEVELS = {"초코라떼": 2}

_link = {
    "drinks": None, "all": {}, "ingredients": None, "all_ingredients": [],
    "last_menu": None, "orig_reward": None
}


def _menu_info(name: str) -> dict:
    return (_link["drinks"] or {}).get(name) or _link["all"].get(name) or {}


def menu_price(name: str) -> int:
    return _menu_info(name).get("price", 0)


def menu_unlock_level(name: str):
    return _menu_info(name).get("unlock_level")


def menus_unlocked_at(machine_level: int):
    return [n for n, info in _link["all"].items() if info.get("unlock_level") == machine_level]


def apply_menu_unlocks(machine_level: int):
    live = _link["drinks"]
    if live is None:
        return
    allowed = {}
    for name, info in _link["all"].items():
        level = info.get("unlock_level")
        if level is None or level <= machine_level:
            allowed[name] = info
    if not allowed:
        allowed = dict(_link["all"])
    live.clear()
    live.update(allowed)

    ing = _link["ingredients"]
    if ing is not None:
        needed = {i for info in allowed.values() for i in info["ingredients"]}
        shown = [i for i in _link["all_ingredients"] if i in needed]
        ing[:] = shown if shown else list(_link["all_ingredients"])


def _link_other_parts():
    _link["all"] = {
        name: {
            **info,
            "unlock_level": info["level"]
        }
        for name, info in DRINK_RECIPES.items()
    }
    _link["drinks"] = None


_link_other_parts()


def brew_time_for(level: int) -> float:
    return round(BREW_TIME_BASE * max(1 - 0.1 * (level - 1), 0.1), 2)


def _machine_effect(lv: int) -> str:
    return f"제조 {brew_time_for(lv)}초 · 메뉴 {len(_menus_available_at(lv))}종"


def _menus_available_at(machine_level: int) -> list:
    return [
        n for n, info in _link["all"].items()
        if info.get("unlock_level") is None or info["unlock_level"] <= machine_level
    ]


FACILITIES = {
    "커피머신": {
        "icon": "☕", "desc": "머신을 업그레이드해 새 메뉴를 열고 더 빨리 만들어요",
        "start_level": 1, "max_level": 5, "costs": [1500, 3000, 6000, 12000],
        "effect": _machine_effect,
    },
    "가게 확장": {
        "icon": "🏪", "desc": "가게를 넓혀 더 크고 근사한 카페로 키워요",
        "start_level": 1, "max_level": 5, "costs": [2000, 4000, 8000, 15000],
        "effect": lambda lv: f"가게 규모 {lv}단계",
    },
}


class Ledger:
    def __init__(self):
        self.revenue = 0
        self.combo_bonus = 0
        self.expense = 0
        self.sales = {}
        self.expenses = {}

    @property
    def profit(self) -> int:
        return self.revenue - self.expense

    @property
    def sold_count(self) -> int:
        return sum(v["count"] for v in self.sales.values())

    @property
    def top_menu(self):
        if not self.sales:
            return None
        return max(self.sales.items(), key=lambda kv: (kv[1]["count"], kv[1]["total"]))[0]

    def add_sale(self, menu: str, amount: int, bonus: int = 0):
        s = self.sales.setdefault(menu, {"count": 0, "total": 0})
        s["count"] += 1
        s["total"] += amount
        self.combo_bonus += bonus
        self.revenue += amount

    def add_expense(self, reason: str, cost: int):
        self.expenses[reason] = self.expenses.get(reason, 0) + cost
        self.expense += cost

    def to_dict(self) -> dict:
        return {
            "revenue": self.revenue,
            "combo_bonus": self.combo_bonus,
            "base_revenue": self.revenue - self.combo_bonus,
            "expense": self.expense,
            "profit": self.profit,
            "sold_count": self.sold_count,
            "top_menu": self.top_menu,
            "sales": {k: dict(v) for k, v in self.sales.items()},
            "expenses": dict(self.expenses),
        }


class Money:
    def __init__(self, start_money: int = START_MONEY):
        self.balance = start_money
        self.total = Ledger()
        self.day = Ledger()
        self.day_number = 1

    @property
    def revenue(self) -> int:
        return self.total.revenue

    def can_afford(self, cost: int) -> bool:
        return self.balance >= cost

    def sell(self, menu: str, amount: int, bonus: int = 0) -> int:
        self.balance += amount
        self.total.add_sale(menu, amount, bonus)
        self.day.add_sale(menu, amount, bonus)
        return amount

    def earn(self, amount: int, menu: str = None):
        if amount <= 0:
            return
        if menu is None:
            menu = _link["last_menu"] or "기타"
            _link["last_menu"] = None
        bonus = max(amount - menu_price(menu), 0)
        self.sell(menu, amount, bonus)

    def spend(self, cost: int, reason: str = "기타") -> bool:
        if cost < 0 or not self.can_afford(cost):
            return False
        self.balance -= cost
        self.total.add_expense(reason, cost)
        self.day.add_expense(reason, cost)
        return True

    def day_summary(self) -> dict:
        d = self.day.to_dict()
        d["day"] = self.day_number
        d["balance"] = self.balance
        return d

    def total_summary(self) -> dict:
        d = self.total.to_dict()
        d["balance"] = self.balance
        return d

    def end_day(self) -> dict:
        summary = self.day_summary()
        self.day = Ledger()
        self.day_number += 1
        return summary


class Upgrade:
    def __init__(self):
        self.facility_levels = {name: info["start_level"] for name, info in FACILITIES.items()}
        apply_menu_unlocks(self.machine_level())

    def upgrade_cost(self, name: str):
        info, cur = FACILITIES[name], self.facility_levels[name]
        if cur >= info["max_level"]:
            return None
        return info["costs"][cur - info["start_level"]]

    def can_upgrade(self, name: str, money: Money) -> bool:
        cost = self.upgrade_cost(name)
        return cost is not None and money.can_afford(cost)

    def buy_upgrade(self, name: str, money: Money) -> bool:
        if name not in FACILITIES or not self.can_upgrade(name, money):
            return False
        next_lv = self.facility_levels[name] + 1
        if not money.spend(self.upgrade_cost(name), f"{name} Lv.{next_lv}"):
            return False
        self.facility_levels[name] = next_lv
        if name == "커피머신":
            apply_menu_unlocks(next_lv)
        return True

    def affordable_count(self, money: Money) -> int:
        return sum(self.can_upgrade(n, money) for n in FACILITIES)

    def effect_text(self, name: str, level=None) -> str:
        lv = self.facility_levels[name] if level is None else level
        return FACILITIES[name]["effect"](lv)

    def next_hint(self, name: str) -> str:
        nxt = self.facility_levels[name] + 1
        if nxt > FACILITIES[name]["max_level"]:
            return ""
        if name == "커피머신":
            menus = menus_unlocked_at(nxt)
            return "🔓 신메뉴: " + ", ".join(menus) if menus else ""
        if name == "가게 확장" and EXPANSION_BACKGROUNDS[nxt] != EXPANSION_BACKGROUNDS[nxt - 1]:
            return "🖼 가게 배경이 바뀌어요!"
        return ""

    def summary(self) -> dict:
        return {name: self.facility_levels[name] for name in FACILITIES}

    def machine_level(self) -> int:
        return self.facility_levels["커피머신"]

    def brew_time(self) -> float:
        return brew_time_for(self.machine_level())

    def is_menu_unlocked(self, menu: str) -> bool:
        level = menu_unlock_level(menu)
        return level is None or level <= self.machine_level()

    def unlocked_menus(self) -> list:
        return [n for n in _link["all"] if self.is_menu_unlocked(n)]

    def filter_unlocked(self, names) -> list:
        return [n for n in names if self.is_menu_unlocked(n)]

    def store_level(self) -> int:
        return self.facility_levels["가게 확장"]

    def expansion_level(self) -> int:
        return EXPANSION_BG_INDEX[self.store_level()]

    def background_index(self) -> int:
        return self.expansion_level()

    def cafe_level(self) -> int:
        return self.background_index() + 1

    def background_path(self) -> str:
        return BACKGROUND_PATHS[self.background_index()]


# UI
BAR_HEIGHT, SHOP_HEIGHT, COLUMNS = 90, 320, 2
BG, SHOP_BG, CARD_BG = "#3b2a20", "#f6ead7", "#fffaf0"
FG, ACCENT, DARK, FONT = "#fff4e0", "#f2b45a", "#2b1a10", "맑은 고딕"


def _label(parent, bg, fg, size, bold=False, **kw):
    return tk.Label(parent, bg=bg, fg=fg, font=(FONT, size, "bold" if bold else "normal"), **kw)


class UpgradePanel(tk.Frame):
    def __init__(self, parent, money: Money, upgrade: Upgrade, on_change=None, on_click=None):
        super().__init__(parent, bg=BG)
        self.money, self.upgrade, self.on_change, self.on_click = money, upgrade, on_change, on_click
        self._click_sound = None
        self.shop_open, self._msg_job = False, None
        self.place(relx=0, rely=1.0, anchor="sw", relwidth=1.0, height=BAR_HEIGHT)
        self._build_bar()
        self._build_shop(parent)
        self.refresh()
        self.lift()

    def _play_click_sfx(self):
        if callable(self.on_click):
            self.on_click()
            return
        try:
            if not pygame.mixer.get_init():
                pygame.mixer.init()
            if self._click_sound is None:
                snd_path = Path(__file__).resolve().parent / "sounds" / "click.mp3"
                if snd_path.exists():
                    self._click_sound = pygame.mixer.Sound(str(snd_path))
                    self._click_sound.set_volume(0.6)
            if self._click_sound is not None:
                self._click_sound.play()
        except Exception:
            pass

    def _build_bar(self):
        self.money_label = _label(self, BG, ACCENT, 18, True)
        self.money_label.pack(side=tk.LEFT, padx=20)
        self.toggle_btn = tk.Button(self, font=(FONT, 13, "bold"), width=16,
                                    relief=tk.RAISED, bd=4, command=self.toggle_shop)
        self.toggle_btn.pack(side=tk.RIGHT, padx=16, pady=14, fill=tk.Y)
        self.msg_label = _label(self, BG, ACCENT, 12, True, wraplength=360, justify="center")
        self.msg_label.pack(side=tk.LEFT, expand=True, fill=tk.BOTH)

    def _build_shop(self, parent):
        self.shop = tk.Frame(parent, bg=SHOP_BG, bd=3, relief=tk.RIDGE)
        header = tk.Frame(self.shop, bg=BG)
        header.pack(fill=tk.X)
        _label(header, BG, ACCENT, 14, True, text="☕ 카페 업그레이드").pack(side=tk.LEFT, padx=12, pady=6)
        tk.Button(header, text="✕ 닫기", font=(FONT, 10, "bold"),
                  command=self.close_shop).pack(side=tk.RIGHT, padx=10, pady=4)

        grid = tk.Frame(self.shop, bg=SHOP_BG)
        grid.pack(fill=tk.BOTH, expand=True, padx=6, pady=4)
        for c in range(COLUMNS):
            grid.columnconfigure(c, weight=1, uniform="card")

        self.cards = {}
        for i, (name, info) in enumerate(FACILITIES.items()):
            card = tk.Frame(grid, bg=CARD_BG, bd=2, relief=tk.GROOVE)
            card.grid(row=i // COLUMNS, column=i % COLUMNS, padx=5, pady=5, sticky="nsew")
            _label(card, CARD_BG, DARK, 12, True, text=f"{info['icon']} {name}").pack(anchor="w", padx=8, pady=(6, 0))
            _label(card, CARD_BG, "#6b5646", 8, text=info["desc"], wraplength=240, justify="left").pack(anchor="w", padx=8)
            pips = _label(card, CARD_BG, "#c9822b", 11)
            effect = _label(card, CARD_BG, DARK, 10, True, wraplength=240, justify="left")
            hint = _label(card, CARD_BG, "#2f7d4f", 9, True, wraplength=240, justify="left")
            btn = tk.Button(card, font=(FONT, 10, "bold"), command=lambda n=name: self._on_buy(n))
            pips.pack(anchor="w", padx=8)
            effect.pack(anchor="w", padx=8)
            hint.pack(anchor="w", padx=8)
            btn.pack(side=tk.BOTTOM, fill=tk.X, padx=8, pady=(4, 8))
            self.cards[name] = {"pips": pips, "effect": effect, "hint": hint, "btn": btn}

    def toggle_shop(self):
        self._play_click_sfx()
        self.close_shop() if self.shop_open else self.open_shop()

    def open_shop(self):
        self.shop_open = True
        self.shop.place(relx=0, rely=1.0, y=-BAR_HEIGHT, anchor="sw", relwidth=1.0, height=SHOP_HEIGHT)
        self.shop.lift()
        self.refresh()

    def close_shop(self):
        self.shop_open = False
        self.shop.place_forget()
        self.refresh()

    def _on_buy(self, name):
        self._play_click_sfx()
        if self.upgrade.buy_upgrade(name, self.money):
            lv = self.upgrade.facility_levels[name]
            msg = f"{name} Lv.{lv} 업그레이드 완료!\n{self.upgrade.effect_text(name)}"
            if name == "커피머신" and menus_unlocked_at(lv):
                msg += "\n🔓 신메뉴 해금: " + ", ".join(menus_unlocked_at(lv))
            self.show_message(msg)
            if self.on_change:
                self.on_change(name)
        self.refresh()

    def _clear_message(self):
        self._msg_job = None
        try:
            self.msg_label.config(text="")
        except tk.TclError:
            pass

    def show_message(self, text: str, ms: int = 3000):
        if self._msg_job is not None:
            self.after_cancel(self._msg_job)
        self.msg_label.config(text=text)
        self._msg_job = self.after(ms, self._clear_message)

    def destroy(self):
        if self._msg_job is not None:
            try:
                self.after_cancel(self._msg_job)
            except tk.TclError:
                pass
            self._msg_job = None
        super().destroy()

    def refresh(self):
        up, money = self.upgrade, self.money
        self.money_label.config(text=f"💰 {money.balance:,}원")
        n = up.affordable_count(money)
        if self.shop_open:
            self.toggle_btn.config(text="▼ 닫기", bg="#8a6f5a", fg="white")
        elif n > 0:
            self.toggle_btn.config(text=f"🛠 업그레이드 ({n})", bg=ACCENT, fg=DARK)
        else:
            self.toggle_btn.config(text="🛠 업그레이드", bg="#6b5646", fg=FG)

        for name, w in self.cards.items():
            lv, cost = up.facility_levels[name], up.upgrade_cost(name)
            w["pips"].config(text="●" * lv + "○" * (FACILITIES[name]["max_level"] - lv))
            w["hint"].config(text=up.next_hint(name))
            if cost is None:
                w["effect"].config(text=f"{up.effect_text(name)}  (최대)")
                w["btn"].config(text="MAX", state=tk.DISABLED, bg="#8a8a8a", fg="white", disabledforeground="white")
            else:
                w["effect"].config(text=f"{up.effect_text(name)} → {up.effect_text(name, lv + 1)}")
                if up.can_upgrade(name, money):
                    w["btn"].config(text=f"업그레이드  {cost:,}원", state=tk.NORMAL, bg=ACCENT, fg=DARK)
                else:
                    w["btn"].config(text=f"자금 부족 ({cost:,}원)", state=tk.DISABLED,
                                    bg="#d9cbb8", fg="#6b5646", disabledforeground="#6b5646")


if __name__ == "__main__":
    root = tk.Tk()
    root.title("업그레이드 UI")
    root.geometry("900x640")
    money, upgrade = Money(5000), Upgrade()

    def on_change(name):
        print(f"[{name}] 변경: 제조 {upgrade.brew_time()}초 / "
              f"메뉴 {upgrade.unlocked_menus()} / 배경 {upgrade.background_path()}")

    panel = UpgradePanel(root, money, upgrade, on_change)

    def test_sell():
        money.sell("테스트음료", 2400, bonus=400)
        panel.refresh()
        print(f"오늘 정산: {money.day_summary()}")

    tk.Button(root, text="판매 기록 테스트 (2400원)", command=test_sell).pack(pady=20)
    root.mainloop()