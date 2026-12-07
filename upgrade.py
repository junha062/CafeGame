import copy
import tkinter as tk

# 설정값
START_MONEY = 0         # 시작 자금
BREW_TIME_BASE = 10.0   # 커피머신 Lv.1 기준 음료 제조 시간(초)
BASE_CAPACITY = 2       # 카운터 기본 수용 손님 수 (좌석 수는 별도로 더해짐)

# 테이블 레벨별 구성 / 좌석 수
TABLE_DESC = {
    1: "테이블 없음",
    2: "테이블+의자 (구형)",
    3: "테이블 확장+4인 의자 (디자인 강화)",
    4: "4인 테이블 2개",
    5: "4인 테이블+소파",
}
TABLE_SEATS = {1: 0, 2: 2, 3: 4, 4: 8, 5: 12}

# 배경 이미지 목록 (cafe_main_integrated의 backgrounds 순서와 동일)
BACKGROUND_PATHS = [
    "images/background/배경.png",
    "images/background/배경이미지2.png",
    "images/background/배경이미지3.png",
]
# 가게 확장 레벨(1~5)에 따른 배경 번호(0~2): 배경 이미지가 3장이라 Lv.2와 Lv.4에서 배경이 바뀜
# 배경 이미지를 늘리면 BACKGROUND_PATHS에 추가하고 이 표의 번호만 고치면 됨
EXPANSION_BG_INDEX = {1: 0, 2: 1, 3: 1, 4: 2, 5: 2}
EXPANSION_BACKGROUNDS = {lv: BACKGROUND_PATHS[i] for lv, i in EXPANSION_BG_INDEX.items()}

# 메뉴 설정 (커피머신 레벨별 해금)
#  - level: 해금되는 커피머신 레벨, price: 판매 가격, ingredients: 재료
#  - 메뉴 파트(drink_main_fixed.DRINKS)에 이미 있는 메뉴는 재료를 그대로 두고
#    해금 레벨만 붙이고, SYNC_SPEC_PRICES가 True면 가격만 이 값으로 맞춤
#  - DRINKS에 없는 메뉴는 불러오는 시점에 메모리에서만 추가함 (메뉴 파트 파일은 수정하지 않음)
SYNC_SPEC_PRICES = True
MENU_SPEC = {
    "에스프레소": {"level": 1, "price": 1000, "ingredients": ["에스프레소"]},
    "아메리카노": {"level": 1, "price": 2000, "ingredients": ["에스프레소", "물"]},                 # hot
    "아이스아메리카노": {"level": 1, "price": 2000, "ingredients": ["에스프레소", "물", "얼음"]},   # ice
    "카페라떼": {"level": 2, "price": 3000, "ingredients": ["에스프레소", "우유"]},
    "바닐라라떼": {"level": 2, "price": 3500, "ingredients": ["에스프레소", "우유", "바닐라시럽"]},
    "에이드": {"level": 3, "price": 4000, "ingredients": ["탄산수", "과일시럽", "얼음"]},
    "스무디": {"level": 4, "price": 5000, "ingredients": ["우유", "과일시럽", "얼음"]},
    "밀크티": {"level": 5, "price": 6000, "ingredients": ["홍차", "우유"]},
    "펄밀크티": {"level": 5, "price": 7000, "ingredients": ["홍차", "우유", "펄"]},               # 밀크티 + 펄 1000원
}
# 위 표에 없는 기존 메뉴의 해금 레벨 (가격은 메뉴 파트 값 그대로)
OTHER_UNLOCK_LEVELS = {"초코라떼": 2}

_link = {"drinks": None, "all": {}, "ingredients": None, "all_ingredients": [],
         "last_menu": None, "orig_reward": None}



def _menu_info(name: str) -> dict:
    return (_link["drinks"] or {}).get(name) or _link["all"].get(name) or {}


def menu_price(name: str) -> int:
    # 메뉴 판매 가격 (메뉴 파트의 값)
    return _menu_info(name).get("price", 0)


def menu_unlock_level(name: str):
    # 메뉴가 해금되는 커피머신 레벨 (정해져 있지 않으면 None = 처음부터 해금)
    return _menu_info(name).get("unlock_level")


def menus_unlocked_at(machine_level: int):
    # 해당 머신 레벨에서 새로 해금되는 메뉴 목록
    return [n for n, info in _link["all"].items() if info.get("unlock_level") == machine_level]


def apply_menu_unlocks(machine_level: int):
    # 머신 레벨에 맞게 DRINKS 안의 메뉴를 해금된 것만 남김 (같은 dict 객체를 그대로 수정)
    # 통합 파일이 list(DRINKS)로 주문 메뉴를 정하고 제조 화면 버튼도 DRINKS로 만들기 때문
    live = _link["drinks"]
    if live is None:
        return
    allowed = {}
    for name, info in _link["all"].items():
        level = info.get("unlock_level")
        if level is None or level <= machine_level:
            allowed[name] = info
    if not allowed:   # 해금된 메뉴가 하나도 없으면 주문이 멈추지 않도록 전체 유지
        allowed = dict(_link["all"])
    live.clear()
    live.update(allowed)

    # 제조 화면의 재료 버튼도 해금된 메뉴에 필요한 것만 남김
    ing = _link["ingredients"]
    if ing is not None:
        needed = {i for info in allowed.values() for i in info["ingredients"]}
        shown = [i for i in _link["all_ingredients"] if i in needed]
        ing[:] = shown if shown else list(_link["all_ingredients"])


def _link_other_parts():
    try:
        import drink_main_fixed
        live = drink_main_fixed.DRINKS
    except Exception:
        print("[upgrade] drink_main_fixed를 찾지 못해 메뉴 가격/해금 연결은 건너뜁니다")
        return
    ingredients = getattr(drink_main_fixed, "INGREDIENTS", None)

    # 1) 메뉴 설정 적용: 없는 메뉴는 추가, 있는 메뉴는 해금 레벨(+가격)만 맞춤
    for name, spec in MENU_SPEC.items():
        if name not in live:
            live[name] = {"ingredients": list(spec["ingredients"]), "price": spec["price"]}
        elif SYNC_SPEC_PRICES:
            live[name]["price"] = spec["price"]
        live[name].setdefault("unlock_level", spec["level"])
        if ingredients is not None:
            for ing in live[name]["ingredients"]:
                if ing not in ingredients:
                    ingredients.append(ing)
    for name, level in OTHER_UNLOCK_LEVELS.items():
        if name in live:
            live[name].setdefault("unlock_level", level)

    _link["drinks"] = live
    _link["all"] = copy.deepcopy(dict(live))
    _link["ingredients"] = ingredients
    _link["all_ingredients"] = list(ingredients) if ingredients is not None else []

    # 2) 손님 보상 = 메뉴 판매 가격
    try:
        import customer
        if _link["orig_reward"] is None:
            _link["orig_reward"] = customer.Customer.get_reward_amount
        orig = _link["orig_reward"]

        def reward_by_menu(self):
            # 서빙한 시간과 상관없이 메뉴 가격이 보상 (보너스 타임 2배는 손님 파트가 곱함)
            # 정산 기록용으로 메뉴 이름도 기억해 둠
            if self.patience <= 0:
                return 0
            name = self.order.menu_name
            _link["last_menu"] = name
            price = menu_price(name)
            return price if price > 0 else orig(self)   # 가격 정보가 없는 메뉴만 기존 방식

        customer.Customer.get_reward_amount = reward_by_menu
    except Exception:
        print("[upgrade] customer를 찾지 못해 손님 보상 연결은 건너뜁니다")


_link_other_parts()


# 업그레이드 시설
def brew_time_for(level: int) -> float:
    # 머신 레벨별 제조 시간: 레벨당 10%씩 단축 (최소 10%)
    return round(BREW_TIME_BASE * max(1 - 0.1 * (level - 1), 0.1), 2)


def _machine_effect(lv: int) -> str:
    return f"제조 {brew_time_for(lv)}초 · 메뉴 {len(_menus_available_at(lv))}종"


def _menus_available_at(machine_level: int) -> list:
    return [n for n, info in _link["all"].items()
            if info.get("unlock_level") is None or info["unlock_level"] <= machine_level]


# icon/desc: 화면 표시, start_level: 시작 레벨, max_level: 최대 레벨,
# costs: 레벨업 비용 리스트 (costs[0]은 start_level에서 다음 레벨로 올리는 비용), effect(lv): 효과 문구
FACILITIES = {
    "커피머신": {
        "icon": "☕", "desc": "머신을 업그레이드해 새 메뉴를 열고 더 빨리 만들어요",
        "start_level": 1, "max_level": 5, "costs": [1500, 3000, 6000, 12000],
        "effect": _machine_effect,
    },
    "테이블": {
        "icon": "🪑", "desc": "테이블과 의자를 늘려 더 많은 손님을 받아요",
        "start_level": 1, "max_level": 5, "costs": [1000, 2500, 5000, 9000],
        "effect": lambda lv: f"{TABLE_DESC[lv]} ({TABLE_SEATS[lv]}석)",
    },
    "가게 확장": {
        "icon": "🏪", "desc": "가게를 넓혀 더 크고 근사한 카페로 키워요",
        "start_level": 1, "max_level": 5, "costs": [2000, 4000, 8000, 15000],
        "effect": lambda lv: f"가게 규모 {lv}단계",
    },
}


# 돈 관리 / 정산 기록
class Ledger:
    # 한 기간(전체 or 하루)의 수익/지출 기록
    def __init__(self):
        self.revenue = 0        # 매출 합계 (실제로 받은 금액)
        self.combo_bonus = 0    # 매출 중 보너스 타임 등으로 메뉴 가격보다 더 받은 금액
        self.expense = 0        # 지출 합계
        self.sales = {}         # {메뉴: {"count": 판매 수, "total": 받은 금액}}
        self.expenses = {}      # {지출 사유: 금액}

    @property
    def profit(self) -> int:
        return self.revenue - self.expense

    @property
    def sold_count(self) -> int:
        return sum(v["count"] for v in self.sales.values())

    @property
    def top_menu(self):
        # 가장 많이 팔린 메뉴 (없으면 None)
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
        # 정산 화면에서 바로 쓸 수 있는 형태
        return {
            "revenue": self.revenue,
            "combo_bonus": self.combo_bonus,
            "base_revenue": self.revenue - self.combo_bonus,   # 보너스 제외 순수 메뉴 매출
            "expense": self.expense,
            "profit": self.profit,
            "sold_count": self.sold_count,
            "top_menu": self.top_menu,
            "sales": {k: dict(v) for k, v in self.sales.items()},
            "expenses": dict(self.expenses),
        }


class Money:
    # 재화 관리: 보유 자금 + 전체/하루 수익·지출 기록 (정산 화면용)
    def __init__(self, start_money: int = START_MONEY):
        self.balance = start_money   # 보유 자금
        self.total = Ledger()        # 게임 전체 누적
        self.day = Ledger()          # 오늘 하루 (end_day()로 마감 후 초기화)
        self.day_number = 1

    @property
    def revenue(self) -> int:        # 누적 매출
        return self.total.revenue

    def can_afford(self, cost: int) -> bool:
        return self.balance >= cost

    def sell(self, menu: str, amount: int, bonus: int = 0) -> int:
        # 음료 판매 기록. amount는 플레이어에게 실제로 들어간 금액 그대로 넘길 것
        # bonus는 amount 중 메뉴 가격보다 더 받은 금액 (모르면 생략)
        self.balance += amount
        self.total.add_sale(menu, amount, bonus)
        self.day.add_sale(menu, amount, bonus)
        return amount

    def earn(self, amount: int, menu: str = None):
        # 통합 파일은 earn(금액)만 호출함. 메뉴 이름은 직전에 계산된 손님 보상에서 가져옴
        if amount <= 0:
            return
        if menu is None:
            menu = _link["last_menu"] or "기타"
            _link["last_menu"] = None
        bonus = max(amount - menu_price(menu), 0)
        self.sell(menu, amount, bonus)

    def spend(self, cost: int, reason: str = "기타") -> bool:
        # 업그레이드 등에 필요한 금액 차감. 돈이 부족하면 False
        if cost < 0 or not self.can_afford(cost):
            return False
        self.balance -= cost
        self.total.add_expense(reason, cost)
        self.day.add_expense(reason, cost)
        return True

    # 정산 화면용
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
        # 하루 마감: 오늘 정산 정보를 반환하고 다음 날로 넘어감 (정산 화면에서 이 값을 표시)
        summary = self.day_summary()
        self.day = Ledger()
        self.day_number += 1
        return summary


# 업그레이드 로직
class Upgrade:
    # 시설(커피머신, 테이블, 가게 확장) 구매·업그레이드와 효과 계산
    def __init__(self):
        self.facility_levels = {name: info["start_level"] for name, info in FACILITIES.items()}
        apply_menu_unlocks(self.machine_level())

    def upgrade_cost(self, name: str):
        # 다음 레벨 비용. 최대 레벨이면 None
        info, cur = FACILITIES[name], self.facility_levels[name]
        if cur >= info["max_level"]:
            return None
        return info["costs"][cur - info["start_level"]]

    def can_upgrade(self, name: str, money: Money) -> bool:
        cost = self.upgrade_cost(name)
        return cost is not None and money.can_afford(cost)

    def buy_upgrade(self, name: str, money: Money) -> bool:
        # 구매 성공 시 Money에서 비용을 차감(지출 기록 포함)하고 레벨 +1
        if name not in FACILITIES or not self.can_upgrade(name, money):
            return False
        next_lv = self.facility_levels[name] + 1
        if not money.spend(self.upgrade_cost(name), f"{name} Lv.{next_lv}"):
            return False
        self.facility_levels[name] = next_lv
        if name == "커피머신":
            apply_menu_unlocks(next_lv)   # 새로 해금된 메뉴를 주문/제조 화면에 반영
        return True

    def affordable_count(self, money: Money) -> int:
        return sum(self.can_upgrade(n, money) for n in FACILITIES)

    def effect_text(self, name: str, level=None) -> str:
        lv = self.facility_levels[name] if level is None else level
        return FACILITIES[name]["effect"](lv)

    def next_hint(self, name: str) -> str:
        # 카드에 보여줄 다음 레벨 보너스 안내 (메뉴 해금 / 배경 변경)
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
        # 정산 화면 등에서 현재 시설 상태를 표시할 때 사용
        return {name: self.facility_levels[name] for name in FACILITIES}

    # ----- 업그레이드 효과 (다른 파트에서 가져다 사용) -----
    def machine_level(self) -> int:
        return self.facility_levels["커피머신"]

    def brew_time(self) -> float:      # 커피머신: 음료 제조 파트에서 사용
        return brew_time_for(self.machine_level())

    def is_menu_unlocked(self, menu: str) -> bool:
        level = menu_unlock_level(menu)
        return level is None or level <= self.machine_level()

    def unlocked_menus(self) -> list:  # 커피머신: 현재 주문 가능한 메뉴 이름 목록
        return [n for n in _link["all"] if self.is_menu_unlocked(n)]

    def filter_unlocked(self, names) -> list:
        # 메뉴 목록을 넘기면 해금된 것만 남겨서 반환
        return [n for n in names if self.is_menu_unlocked(n)]

    def table_level(self) -> int:      # 테이블: 좌석/가구 배치 단계
        return self.facility_levels["테이블"]

    def seats(self) -> int:            # 테이블: 앉을 수 있는 좌석 수
        return TABLE_SEATS[self.table_level()]

    def max_customers(self) -> int:    # 테이블: 카운터 + 좌석 수
        return BASE_CAPACITY + self.seats()

    def store_level(self) -> int:      # 가게 확장 실제 레벨 (1~5)
        return self.facility_levels["가게 확장"]

    def expansion_level(self) -> int:
        # 통합 파일의 배경 코드가 min(expansion_level(), 2)를 배경 번호로 쓰기 때문에 배경 번호(0~2)를 반환
        return EXPANSION_BG_INDEX[self.store_level()]

    def background_index(self) -> int:  # 배경 번호 0~2 (BACKGROUND_PATHS / backgrounds 리스트의 인덱스)
        return self.expansion_level()

    def cafe_level(self) -> int:        # 배경 레벨 1~3 (manager.set_cafe_level(level)에 그대로 전달 가능)
        return self.background_index() + 1

    def background_path(self) -> str:   # 가게 확장 단계에 맞는 배경 이미지 경로
        return BACKGROUND_PATHS[self.background_index()]


# UI
BAR_HEIGHT, SHOP_HEIGHT, COLUMNS = 90, 260, 3
BG, SHOP_BG, CARD_BG = "#3b2a20", "#f6ead7", "#fffaf0"
FG, ACCENT, DARK, FONT = "#fff4e0", "#f2b45a", "#2b1a10", "맑은 고딕"


def _label(parent, bg, fg, size, bold=False, **kw):
    return tk.Label(parent, bg=bg, fg=fg, font=(FONT, size, "bold" if bold else "normal"), **kw)


class UpgradePanel(tk.Frame):
    # 화면 하단 상태바(보유 자금 + 업그레이드 버튼). 버튼을 누르면 상태바 위로 상점이 열림.
    # place()로 배치하므로 부모 창이 pack/grid 중 무엇을 쓰든 충돌하지 않음.
    # on_change(name): 업그레이드 구매 시 호출. 메인 화면에서 brew_time(), max_customers(),
    #                  unlocked_menus(), table_level(), background_path() 등을 다시 읽어 반영
    def __init__(self, parent, money: Money, upgrade: Upgrade, on_change=None):
        super().__init__(parent, bg=BG)
        self.money, self.upgrade, self.on_change = money, upgrade, on_change
        self.shop_open, self._msg_job = False, None
        self.place(relx=0, rely=1.0, anchor="sw", relwidth=1.0, height=BAR_HEIGHT)
        self._build_bar()
        self._build_shop(parent)
        self.refresh()
        self.lift()

    def _build_bar(self):
        self.money_label = _label(self, BG, ACCENT, 18, True)
        self.money_label.pack(side=tk.LEFT, padx=20)
        self.toggle_btn = tk.Button(self, font=(FONT, 13, "bold"), width=16,
                                    relief=tk.RAISED, bd=4, command=self.toggle_shop)
        self.toggle_btn.pack(side=tk.RIGHT, padx=16, pady=14, fill=tk.Y)
        # 알림 메시지(구매 완료 등)가 뜨는 가운데 영역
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
            btn.pack(fill=tk.X, padx=8, pady=(4, 8))
            self.cards[name] = {"pips": pips, "effect": effect, "hint": hint, "btn": btn}

    def toggle_shop(self):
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
        if self.upgrade.buy_upgrade(name, self.money):
            lv = self.upgrade.facility_levels[name]
            msg = f"{name} Lv.{lv} 업그레이드 완료!\n{self.upgrade.effect_text(name)}"
            if name == "커피머신" and menus_unlocked_at(lv):   # 메뉴 해금 안내
                msg += "\n🔓 신메뉴 해금: " + ", ".join(menus_unlocked_at(lv))
            self.show_message(msg)
            if self.on_change:   # 메인 화면이 제조 시간/수용 손님/메뉴/배경 등을 다시 읽도록 알림
                self.on_change(name)
        self.refresh()

    def _clear_message(self):
        self._msg_job = None
        try:
            self.msg_label.config(text="")
        except tk.TclError:   # 화면 전환으로 패널이 이미 사라진 경우
            pass

    def show_message(self, text: str, ms: int = 3000):
        if self._msg_job is not None:
            self.after_cancel(self._msg_job)
        self.msg_label.config(text=text)
        self._msg_job = self.after(ms, self._clear_message)

    def destroy(self):
        # 예약된 메시지 지우기 작업이 남아 있으면 취소 (show_game이 화면을 다시 만들 때 오류 방지)
        if self._msg_job is not None:
            try:
                self.after_cancel(self._msg_job)
            except tk.TclError:
                pass
            self._msg_job = None
        super().destroy()

    def refresh(self):
        # 돈/업그레이드 상태가 바뀔 때마다 호출
        up, money = self.upgrade, self.money
        self.money_label.config(text=f"💰 {money.balance:,}원")
        n = up.affordable_count(money)   # 살 수 있는 업그레이드가 있으면 개수 표시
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


if __name__ == "__main__":   # 직접 실행했을 때만 단독 확인용 (import 시에는 실행되지 않음)
    root = tk.Tk()
    root.title("업그레이드 UI")
    root.geometry("900x640")
    money, upgrade = Money(5000), Upgrade()

    def on_change(name):
        print(f"[{name}] 변경: 제조 {upgrade.brew_time()}초 / 최대 손님 {upgrade.max_customers()}명 / "
              f"메뉴 {upgrade.unlocked_menus()} / 배경 {upgrade.background_path()}")

    panel = UpgradePanel(root, money, upgrade, on_change)

    def test_sell():   # 테스트: 판매 2400원(보너스 400원 포함)을 기록
        money.sell("테스트음료", 2400, bonus=400)
        panel.refresh()
        print(f"오늘 정산: {money.day_summary()}")

    tk.Button(root, text="판매 기록 테스트 (2400원)", command=test_sell).pack(pady=20)
    root.mainloop()