import tkinter as tk

# 설정값 (임시 - 팀 협의 후 수정)
START_MONEY = 0         # 시작 자금
BREW_TIME_BASE = 10.0   # 기본 음료 제조 시간(초)
BASE_CAPACITY = 2       # 기본 수용 손님 수

# 업그레이드 시설 (icon/desc: 화면 표시, max_level: 최대 레벨,
#                  base_cost: 첫 구매 비용, cost_growth: 레벨마다 비용 배율, effect(lv): 효과 문구)
FACILITIES = {
    "커피머신": {
        "icon": "☕", "desc": "좋은 머신으로 음료를 더 빨리 만들어요",
        "max_level": 5, "base_cost": 100, "cost_growth": 1.8,
        "effect": lambda lv: f"제조 {round(BREW_TIME_BASE * max(1 - 0.1 * lv, 0.1), 1)}초",
    },
    "테이블": {
        "icon": "🪑", "desc": "자리가 늘어 더 많은 손님을 받아요",
        "max_level": 5, "base_cost": 150, "cost_growth": 1.8,
        "effect": lambda lv: f"수용 손님 {BASE_CAPACITY + lv}명",
    },
    "가게 확장": {
        "icon": "🏪", "desc": "가게를 넓혀 더 크고 근사한 카페로 키워요",
        "max_level": 5, "base_cost": 200, "cost_growth": 1.8,
        "effect": lambda lv: "기본 가게" if lv == 0 else f"가게 규모 {lv}단계",
    },
}


class Money:
    # 재화 관리: 보유 자금과 누적 매출
    def __init__(self, start_money: int = START_MONEY):
        self.balance = start_money   # 보유 자금
        self.revenue = 0             # 누적 매출

    def can_afford(self, cost: int) -> bool:
        return self.balance >= cost

    def earn(self, price: int):
        # 음료 판매 성공 시 판매 금액만큼 자금/매출 증가
        self.balance += price
        self.revenue += price

    def spend(self, cost: int) -> bool:
        # 업그레이드 등에 필요한 금액 차감. 돈이 부족하면 False
        if not self.can_afford(cost):
            return False
        self.balance -= cost
        return True


class Upgrade:
    # 시설(커피머신, 테이블) 구매·업그레이드와 효과 계산
    def __init__(self):
        self.facility_levels = {name: 0 for name in FACILITIES}

    def upgrade_cost(self, name: str):
        # 다음 레벨 비용. 최대 레벨이면 None
        info, cur = FACILITIES[name], self.facility_levels[name]
        if cur >= info["max_level"]:
            return None
        return int(info["base_cost"] * info["cost_growth"] ** cur)

    def can_upgrade(self, name: str, money: Money) -> bool:
        cost = self.upgrade_cost(name)
        return cost is not None and money.can_afford(cost)

    def buy_upgrade(self, name: str, money: Money) -> bool:
        # 구매 성공 시 Money에서 비용을 차감하고 레벨 +1
        if name not in FACILITIES or not self.can_upgrade(name, money):
            return False
        money.spend(self.upgrade_cost(name))
        self.facility_levels[name] += 1
        return True

    def affordable_count(self, money: Money) -> int:
        return sum(self.can_upgrade(n, money) for n in FACILITIES)

    def effect_text(self, name: str, level=None) -> str:
        lv = self.facility_levels[name] if level is None else level
        return FACILITIES[name]["effect"](lv)

    # 업그레이드 효과 (다른 파트에서 가져다 사용)
    def brew_time(self) -> float:      # 커피머신 → 음료 제조 파트
        return round(BREW_TIME_BASE * max(1 - 0.1 * self.facility_levels["커피머신"], 0.1), 2)

    def max_customers(self) -> int:    # 테이블 → 손님/주문 파트
        return BASE_CAPACITY + self.facility_levels["테이블"]

    def expansion_level(self) -> int:   # 가게 확장 → 메인 화면 (단계에 따라 카페 배경/크기 변경)
        return self.facility_levels["가게 확장"]


# UI 상수
BAR_HEIGHT, SHOP_HEIGHT, COLUMNS = 90, 230, 3
BG, SHOP_BG, CARD_BG = "#3b2a20", "#f6ead7", "#fffaf0"
FG, ACCENT, DARK, FONT = "#fff4e0", "#f2b45a", "#2b1a10", "맑은 고딕"


def _label(parent, bg, fg, size, bold=False, **kw):
    return tk.Label(parent, bg=bg, fg=fg, font=(FONT, size, "bold" if bold else "normal"), **kw)


class UpgradePanel(tk.Frame):
    # 화면 하단 상태바(보유 자금 + 업그레이드 버튼). 버튼을 누르면 상태바 위로 상점이 열림.
    # place()로 배치하므로 부모 창이 pack/grid 중 무엇을 쓰든 충돌하지 않음.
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
            effect = _label(card, CARD_BG, DARK, 10, True)
            btn = tk.Button(card, font=(FONT, 10, "bold"), command=lambda n=name: self._on_buy(n))
            pips.pack(anchor="w", padx=8)
            effect.pack(anchor="w", padx=8)
            btn.pack(fill=tk.X, padx=8, pady=(4, 8))
            self.cards[name] = {"pips": pips, "effect": effect, "btn": btn}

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
            self.show_message(f"{name} Lv.{lv} 업그레이드 완료!\n{self.upgrade.effect_text(name)}")
            if self.on_change:   # 메인 화면이 제조 시간/수용 손님 등을 다시 읽도록 알림
                self.on_change(name)
        self.refresh()

    def show_message(self, text: str, ms: int = 3000):
        if self._msg_job is not None:
            self.after_cancel(self._msg_job)
        self.msg_label.config(text=text)
        self._msg_job = self.after(ms, lambda: self.msg_label.config(text=""))

    def refresh(self):
        # 돈/업그레이드 상태가 바뀔 때마다 호출 (예: 음료 판매 후 money.earn() 하고 panel.refresh())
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
    UpgradePanel(root, Money(1000), Upgrade())   # 구매 확인용으로 자금 1000원으로 시작
    root.mainloop()
