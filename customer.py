import os
import random
import tkinter as tk

try:
    from PIL import Image, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False
    print("[안내] Pillow 설치 필요: python -m pip install pillow")

MACHINE_MENUS_BY_LEVEL = {
    1: ["에스프레소", "따뜻한 아메리카노", "아이스 아메리카노"],
    2: ["따뜻한 바닐라라떼", "아이스 바닐라라떼", "따뜻한 카페라떼", "아이스 카페라떼"],
    3: ["딸기 에이드", "블루베리 에이드", "레몬 에이드"],
    4: ["딸기 스무디", "블루베리 스무디", "망고 스무디"],
    5: ["밀크티"],
}

# 메뉴별 기본 판매 가격 (펄 추가 시 +1,000원)
MENU_PRICES = {
    # 1레벨
    "에스프레소": 1000,
    "따뜻한 아메리카노": 2000,
    "아이스 아메리카노": 2000,
    # 2레벨
    "따뜻한 카페라떼": 3000,
    "아이스 카페라떼": 3000,
    "따뜻한 바닐라라떼": 3500,
    "아이스 바닐라라떼": 3500,
    # 3레벨
    "딸기 에이드": 4000,
    "블루베리 에이드": 4000,
    "레몬 에이드": 4000,
    # 4레벨
    "딸기 스무디": 5000,
    "블루베리 스무디": 5000,
    "망고 스무디": 5000,
    # 5레벨
    "밀크티": 6000,
    "밀크티(펄 추가)": 7000,
}

PEARL_EXTRA_PRICE = 1000


def get_unlocked_menus(level=1):
    """1단계부터 현재 level(1~5)까지의 누적 주문 가능 메뉴 반환"""
    clamped_level = max(1, min(5, int(level)))
    unlocked = []
    for lv in range(1, clamped_level + 1):
        for menu in MACHINE_MENUS_BY_LEVEL.get(lv, []):
            if menu not in unlocked:
                unlocked.append(menu)
    return unlocked


def get_menu_price(menu_name, pearl_count=0):
    """메뉴 이름과 펄 추가 횟수에 따른 판매 가격 반환"""
    base_price = MENU_PRICES.get(menu_name, 1000)
    return base_price + (max(0, int(pearl_count)) * PEARL_EXTRA_PRICE)


DEFAULT_MENUS = get_unlocked_menus(1)


# =========================================================
# 0. 이미지 로드 도우미 함수
# =========================================================
def _resolve_image_path(file_path):
    if os.path.exists(file_path):
        return file_path
    root_path, ext = os.path.splitext(file_path)
    for cand_ext in (".png", ".PNG", ".jpg", ".JPG", ".jpeg", ".JPEG"):
        cand = root_path + cand_ext
        if os.path.exists(cand):
            return cand
    return None


def load_transparent_image(file_path, size=(190, 230)):
    if not HAS_PIL:
        return None
    resolved = _resolve_image_path(file_path)
    if not resolved:
        return None
    img = Image.open(resolved).convert("RGBA")
    img = img.resize(size, Image.Resampling.NEAREST)
    datas = img.getdata()
    new_data = [
        (255, 255, 255, 0) if (r > 240 and g > 240 and b > 240) else (r, g, b, a)
        for (r, g, b, a) in datas
    ]
    img.putdata(new_data)
    return ImageTk.PhotoImage(img)


def load_bg_image(file_path, size=(800, 500)):
    if not HAS_PIL:
        return None
    resolved = _resolve_image_path(file_path)
    if not resolved:
        return None
    img = Image.open(resolved).convert("RGBA")
    img = img.resize(size, Image.Resampling.LANCZOS)
    return ImageTk.PhotoImage(img)


def load_button_image(file_path, size=(180, 58), white_threshold=238):
    """흰색 배경을 투명화(누끼)하고 버튼 영역만 크롭한 뒤 리사이즈"""
    if not HAS_PIL:
        return None
    resolved = _resolve_image_path(file_path)
    if not resolved:
        return None

    img = Image.open(resolved).convert("RGBA")
    width, height = img.size
    pixels = img.load()

    # 외곽에서 연결된 흰색 배경만 투명 처리 (버튼 내부 밝은 하이라이트 보호)
    visited = set()
    stack = []

    def is_bg_white(x, y):
        r, g, b, a = pixels[x, y]
        return a > 0 and r >= white_threshold and g >= white_threshold and b >= white_threshold

    for x in range(width):
        if is_bg_white(x, 0):
            stack.append((x, 0))
        if is_bg_white(x, height - 1):
            stack.append((x, height - 1))
    for y in range(height):
        if is_bg_white(0, y):
            stack.append((0, y))
        if is_bg_white(width - 1, y):
            stack.append((width - 1, y))

    while stack:
        x, y = stack.pop()
        if (x, y) in visited:
            continue
        visited.add((x, y))
        if not is_bg_white(x, y):
            continue
        r, g, b, _ = pixels[x, y]
        pixels[x, y] = (r, g, b, 0)

        if x > 0:
            stack.append((x - 1, y))
        if x + 1 < width:
            stack.append((x + 1, y))
        if y > 0:
            stack.append((x, y - 1))
        if y + 1 < height:
            stack.append((x, y + 1))

    # 남은 잔여 흰색 테두리 픽셀 정리
    for y in range(height):
        for x in range(width):
            r, g, b, a = pixels[x, y]
            if a > 0 and r > 245 and g > 245 and b > 245:
                pixels[x, y] = (255, 255, 255, 0)

    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)

    img = img.resize(size, Image.Resampling.NEAREST)
    return ImageTk.PhotoImage(img)


# =========================================================
# 1. 주문 클래스 (Order)
# =========================================================
class Order:
    def __init__(self, menu_list=None, last_menu=None):
        menus = menu_list if menu_list else DEFAULT_MENUS
        if last_menu and len(menus) > 1:
            candidates = [m for m in menus if m != last_menu]
            self.menu_name = random.choice(candidates)
        else:
            self.menu_name = random.choice(menus)

    def check_order(self, player_drink):
        return self.menu_name == player_drink


# =========================================================
# 2. 손님 클래스 (Customer)
# =========================================================
class Customer:
    def __init__(self, customer_type, image, menu_list=None, last_menu=None, max_patience=30.0):
        self.customer_type = customer_type
        self.image = image
        self.order = Order(menu_list, last_menu)

        self.max_patience = max_patience
        self.patience = max_patience
        self.status = "waiting"  # waiting / reacting / success / fail
        self.reaction_text = ""
        self.reaction_is_good = True

    def update_patience(self, dt=0.1, is_bonus_time=False):
        if self.status != "waiting" or is_bonus_time:
            return self.status
        self.patience -= dt
        if self.patience <= 0:
            self.patience = 0
            self.status = "fail"
        return self.status

    def get_patience_ratio(self):
        return self.patience / self.max_patience

    def get_reward_amount(self):
        """시간 초과 시 0원, 제한 시간 내 서빙 시 해당 메뉴 가격 반환"""
        if self.patience <= 0.0:
            return 0
        return get_menu_price(self.order.menu_name)


# =========================================================
# 3. 손님 & 주문 매니저 (CustomerManager)
# =========================================================
class CustomerManager:
    def __init__(
        self,
        canvas,
        bg_images,
        customer_images,
        on_make_click_callback,
        on_money_change_callback=None,
        cust_pos=(260, 228),
        bubble_offset=(185, -105),
        make_btn_image=None,
        make_btn_pos=(685, 380),
    ):
        self.canvas = canvas
        self.bg_images = bg_images
        self.customer_images = customer_images
        self.on_make_click = on_make_click_callback
        self.on_money_change = on_money_change_callback

        self.cust_x, self.cust_y = cust_pos
        self.bubble_x = self.cust_x + bubble_offset[0]
        self.bubble_y = self.cust_y + bubble_offset[1]

        self.make_btn_image = make_btn_image
        self.make_btn_x, self.make_btn_y = make_btn_pos
        self.make_btn_ids = []

        self.cafe_level = 1
        self.bg_item_id = None

        # 보유 자금 관리
        self.money = 0

        self.current_customer = None
        self.last_ordered_menu = None
        self.spawn_timer = 0.0
        self.reaction_timer = 0.0

        self.combo = 0
        self.bonus_time_left = 0.0
        self.is_peak_time = False

        self.ui_ids = []
        self.patience_bar_id = None
        self.timer_text_id = None
        self.bonus_banner_ids = []

        self.draw_background()
        self.draw_make_button()

    def add_money(self, amount: int):
        self.money += amount
        if self.on_money_change:
            self.on_money_change(self.money)

    def draw_background(self):
        if not self.bg_images:
            return
        idx = min(max(self.cafe_level - 1, 0), len(self.bg_images) - 1)
        bg_img = self.bg_images[idx]
        if self.bg_item_id:
            self.canvas.delete(self.bg_item_id)
        if bg_img:
            self.bg_item_id = self.canvas.create_image(400, 250, image=bg_img, tags="bg")
            self.canvas.tag_lower("bg")

    def set_cafe_level(self, level: int):
        self.cafe_level = level
        self.draw_background()

    def draw_make_button(self):
        """오른쪽 아래 '제조하러 가기' 버튼 렌더링 (말풍선 클릭 이동 대신 이 버튼만 사용)"""
        for bid in self.make_btn_ids:
            self.canvas.delete(bid)
        self.make_btn_ids.clear()

        can_click = bool(self.current_customer and self.current_customer.status == "waiting")
        bx, by = self.make_btn_x, self.make_btn_y

        if self.make_btn_image:
            img_id = self.canvas.create_image(bx, by, image=self.make_btn_image, tags="go_make_btn")
            self.make_btn_ids.append(img_id)
        else:
            w, h = 90, 29
            rect_id = self.canvas.create_rectangle(
                bx - w, by - h, bx + w, by + h,
                fill="#F5B82E" if can_click else "#B0A698",
                outline="#4A2E14",
                width=3,
                tags="go_make_btn",
            )
            txt_id = self.canvas.create_text(
                bx, by,
                text="제조하러 가기",
                font=("맑은 고딕", 12, "bold"),
                fill="#3A1E0A",
                tags="go_make_btn",
            )
            self.make_btn_ids.extend([rect_id, txt_id])

        self.canvas.tag_unbind("go_make_btn", "<Button-1>")
        self.canvas.tag_unbind("go_make_btn", "<Enter>")
        self.canvas.tag_unbind("go_make_btn", "<Leave>")

        if can_click:
            self.canvas.tag_bind("go_make_btn", "<Button-1>", self._handle_make_btn_click)
            self.canvas.tag_bind("go_make_btn", "<Enter>", lambda e: self.canvas.config(cursor="hand2"))
            self.canvas.tag_bind("go_make_btn", "<Leave>", lambda e: self.canvas.config(cursor=""))

    @property
    def is_bonus_time(self):
        return self.bonus_time_left > 0

    def activate_bonus_time(self, duration=10.0):
        self.bonus_time_left = duration
        self.draw_bonus_banner()

    def draw_bonus_banner(self):
        for bid in self.bonus_banner_ids:
            self.canvas.delete(bid)
        self.bonus_banner_ids.clear()
        if not self.is_bonus_time:
            return
        bg = self.canvas.create_rectangle(235, 10, 685, 46, fill="#FF6B00", outline="#FFE600", width=2)
        txt = self.canvas.create_text(
            460, 28,
            text=f"🔥 BONUS TIME ({self.bonus_time_left:.1f}초) 수익 2배!",
            font=("맑은 고딕", 11, "bold"), fill="white"
        )
        self.bonus_banner_ids.extend([bg, txt])

    def spawn_customer(self, unlocked_menus=None):
        menus = unlocked_menus if unlocked_menus else DEFAULT_MENUS
        name, img = random.choice(list(self.customer_images.items()))
        patience = 30.0
        self.current_customer = Customer(name, img, menus, self.last_ordered_menu, patience)
        self.last_ordered_menu = self.current_customer.order.menu_name
        self.draw_customer_ui()
        self.draw_make_button()

    def draw_customer_ui(self):
        self.clear_ui()
        if not self.current_customer:
            return

        # 1. 손님 캐릭터
        if self.current_customer.image:
            c_id = self.canvas.create_image(self.cust_x, self.cust_y, image=self.current_customer.image)
            self.ui_ids.append(c_id)
        else:
            head = self.canvas.create_oval(self.cust_x - 45, self.cust_y - 90, self.cust_x + 45, self.cust_y, fill="#FFD1A4")
            body = self.canvas.create_rectangle(self.cust_x - 60, self.cust_y, self.cust_x + 60, self.cust_y + 105, fill="#6C9BCF")
            self.ui_ids.extend([head, body])

        bx, by = self.bubble_x, self.bubble_y
        w, h = 135, 42
        bubble_points = [
            bx - w, by - h, bx + w, by - h, bx + w, by + h,
            bx - 30, by + h, bx - 65, by + h + 25, bx - 50, by + h, bx - w, by + h
        ]

        if self.current_customer.status == "waiting":
            bg_id = self.canvas.create_polygon(bubble_points, fill="white", outline="#4A3525", width=3, tags="order_bubble")
            txt_id = self.canvas.create_text(
                bx, by,
                text=f"☕ {self.current_customer.order.menu_name} 주세요!",
                font=("맑은 고딕", 12, "bold"), fill="#2B1B12", tags="order_bubble"
            )

            timer_bg = self.canvas.create_rectangle(bx - 105, by - h - 26, bx + 125, by - h - 4, fill="white", outline="#4A3525", width=2)
            bar_bg = self.canvas.create_rectangle(bx - 100, by - h - 22, bx + 45, by - h - 8, fill="#DDDDDD", outline="#4A3525")
            self.patience_bar_id = self.canvas.create_rectangle(bx - 100, by - h - 22, bx + 45, by - h - 8, fill="#5CB85C", outline="")
            self.timer_text_id = self.canvas.create_text(
                bx + 82, by - h - 15,
                text=f"⏱ {self.current_customer.patience:.1f}초",
                font=("맑은 고딕", 10, "bold"), fill="#2B1B12"
            )
            self.ui_ids.extend([
                bg_id, txt_id,
                timer_bg, bar_bg, self.patience_bar_id, self.timer_text_id
            ])

        elif self.current_customer.status == "reacting":
            is_happy = self.current_customer.reaction_is_good
            bg_color = "#E8F8F5" if is_happy else "#FDEDEC"
            border_color = "#1ABC9C" if is_happy else "#E74C3C"

            bg_id = self.canvas.create_polygon(bubble_points, fill=bg_color, outline=border_color, width=3)
            txt_id = self.canvas.create_text(
                bx, by,
                text=self.current_customer.reaction_text,
                font=("맑은 고딕", 11, "bold"), fill="#2B1B12", justify="center"
            )
            self.ui_ids.extend([bg_id, txt_id])

    def _handle_make_btn_click(self, event):
        if self.current_customer and self.current_customer.status == "waiting" and self.on_make_click:
            self.on_make_click(self.current_customer.order.menu_name)

    def update_timer_ui(self):
        if not self.current_customer or self.current_customer.status != "waiting" or not self.patience_bar_id:
            return
        ratio = self.current_customer.get_patience_ratio()
        bx, by = self.bubble_x, self.bubble_y
        h = 42
        new_x2 = (bx - 100) + (145 * ratio)
        self.canvas.coords(self.patience_bar_id, bx - 100, by - h - 22, new_x2, by - h - 8)

        if self.is_bonus_time:
            self.canvas.itemconfig(self.patience_bar_id, fill="#FF9800")
            self.canvas.itemconfig(self.timer_text_id, text="⏸ 정지!", fill="#FF6B00")
        else:
            color = "#D9534F" if self.current_customer.patience < 10.0 else ("#F0AD4E" if self.current_customer.patience < 20.0 else "#5CB85C")
            self.canvas.itemconfig(self.patience_bar_id, fill=color)
            self.canvas.itemconfig(
                self.timer_text_id,
                text=f"⏱ {self.current_customer.patience:.1f}초",
                fill="#D9534F" if self.current_customer.patience < 10.0 else "#2B1B12"
            )

    def clear_ui(self):
        self.canvas.config(cursor="")
        for uid in self.ui_ids:
            self.canvas.delete(uid)
        self.ui_ids.clear()
        self.patience_bar_id = None
        self.timer_text_id = None

    def serve_drink(self, player_drink):
        if not self.current_customer or self.current_customer.status != "waiting":
            return None

        is_correct = self.current_customer.order.check_order(player_drink)
        if is_correct:
            self.combo += 1
            reward = self.current_customer.get_reward_amount()
            multiplier = 2 if self.is_bonus_time else 1
            earned = reward * multiplier

            if self.combo >= 3 and not self.is_bonus_time:
                self.activate_bonus_time(duration=10.0)

            self.add_money(earned)

            bonus_tag = " (🔥보너스 2배!)" if multiplier == 2 else ""
            self.current_customer.status = "reacting"
            self.current_customer.reaction_is_good = True
            self.current_customer.reaction_text = (
                f"감사합니다! 😊 ({self.combo}콤보)\n"
                f"💰 +{earned:,}원 획득!{bonus_tag}"
            )
            self.reaction_timer = 1.0

            result = {
                "success": True,
                "menu": player_drink,
                "earned": earned,
                "total_money": self.money,
                "combo": self.combo,
                "bonus_time": self.is_bonus_time
            }
        else:
            self.combo = 0
            self.current_customer.status = "reacting"
            self.current_customer.reaction_is_good = False
            self.current_customer.reaction_text = "제가 시킨 건 이게 아닌데요! 😠\n(0원)"
            self.reaction_timer = 1.0

            result = {"success": False, "reason": "wrong_drink", "earned": 0, "combo": 0, "bonus_time": False}

        self.draw_customer_ui()
        self.draw_make_button()
        return result

    def update(self, unlocked_menus=None, dt=0.1):
        if self.is_bonus_time:
            self.bonus_time_left -= dt
            if self.bonus_time_left <= 0:
                self.bonus_time_left = 0
                self.combo = 0
            self.draw_bonus_banner()

        if self.current_customer:
            if self.current_customer.status == "reacting":
                self.reaction_timer -= dt
                if self.reaction_timer <= 0:
                    self.spawn_customer(unlocked_menus)
                return None

            status = self.current_customer.update_patience(dt, is_bonus_time=self.is_bonus_time)
            if status == "fail":
                self.combo = 0
                self.current_customer.status = "reacting"
                self.current_customer.reaction_is_good = False
                self.current_customer.reaction_text = "시간 초과! 안 사요! 💢 (0원)"
                self.reaction_timer = 1.0
                self.draw_customer_ui()
                self.draw_make_button()
                return {"success": False, "reason": "timeout", "earned": 0, "combo": 0, "bonus_time": False}
            else:
                self.update_timer_ui()
                return None
        else:
            self.spawn_timer -= dt
            if self.spawn_timer <= 0:
                self.spawn_customer(unlocked_menus)
            return None


# =========================================================
# 4. 메인 실행부 (단독 테스트용)
# =========================================================
if __name__ == "__main__":
    root = tk.Tk()
    root.title("카페 타이쿤 - 손님 및 주문 시스템")
    root.geometry("800x500")
    root.resizable(False, False)

    base_dir = os.path.dirname(os.path.abspath(__file__))

    bg_images = [
        load_bg_image(os.path.join(base_dir, "images", "background", "order1.PNG"), size=(800, 500)),
        load_bg_image(os.path.join(base_dir, "images", "background", "order2.PNG"), size=(800, 500)),
        load_bg_image(os.path.join(base_dir, "images", "background", "order3.PNG"), size=(800, 500)),
        load_bg_image(os.path.join(base_dir, "images", "background", "order4.PNG"), size=(800, 500)),
        load_bg_image(os.path.join(base_dir, "images", "background", "order5.PNG"), size=(800, 500)),
    ]

    customer_imgs = {
        "할아버지": load_transparent_image(os.path.join(base_dir, "images", "customer", "할아버지.PNG"), size=(190, 230)),
        "학생": load_transparent_image(os.path.join(base_dir, "images", "customer", "학생.PNG"), size=(190, 230)),
        "직장인": load_transparent_image(os.path.join(base_dir, "images", "customer", "직장인.PNG"), size=(190, 230)),
        "손님1": load_transparent_image(os.path.join(base_dir, "images", "customer", "customer1.PNG"), size=(190, 230)),
        "손님2": load_transparent_image(os.path.join(base_dir, "images", "customer", "customer2.PNG"), size=(190, 230)),
        "손님3": load_transparent_image(os.path.join(base_dir, "images", "customer", "customer3.PNG"), size=(190, 230)),
        "손님4": load_transparent_image(os.path.join(base_dir, "images", "customer", "customer4.PNG"), size=(190, 230)),
        "손님5": load_transparent_image(os.path.join(base_dir, "images", "customer", "customer5.PNG"), size=(190, 230)),
    }

    make_btn_img = load_button_image(
        os.path.join(base_dir, "images", "background", "makebutton.PNG"),
        size=(180, 58),
    )

    # [화면 1] 카운터 화면
    counter_frame = tk.Frame(root)
    counter_frame.pack(fill="both", expand=True)

    canvas = tk.Canvas(counter_frame, width=800, height=500, bg="#F5E6D3")
    canvas.pack()

    # 화면 위쪽 보유 자금 표시 UI
    money_label = tk.Label(
        counter_frame,
        text="💰 보유 자금: 0원",
        font=("맑은 고딕", 12, "bold"),
        bg="#FFFDF7",
        fg="#2E7D32",
        relief="ridge",
        bd=2,
        padx=12,
        pady=4,
    )
    money_label.place(x=15, y=10)

    def update_money_display(new_amount):
        text = f"💰 보유 자금: {new_amount:,}원"
        money_label.config(text=text)
        make_money_label.config(text=text)

    test_machine_level = tk.IntVar(value=1)

    def cycle_machine_level():
        next_lv = (test_machine_level.get() % 5) + 1
        test_machine_level.set(next_lv)
        manager.set_cafe_level(next_lv)
        lv_btn.config(text=f"머신 Lv.{next_lv}")
        print(f"[테스트] 머신 Lv.{next_lv} 해금 누적 메뉴:", get_unlocked_menus(next_lv))

    lv_btn = tk.Button(counter_frame, text="머신 Lv.1", font=("맑은 고딕", 9, "bold"), command=cycle_machine_level)
    lv_btn.place(x=705, y=10)

    # [화면 2] 음료 제조 화면
    make_frame = tk.Frame(root, bg="#FFF8EE")

    make_money_label = tk.Label(
        make_frame,
        text="💰 보유 자금: 0원",
        font=("맑은 고딕", 12, "bold"),
        bg="#FFFDF7",
        fg="#2E7D32",
        relief="ridge",
        bd=2,
        padx=12,
        pady=4,
    )
    make_money_label.place(x=15, y=10)

    make_timer_label = tk.Label(
        make_frame,
        text="⏱ 남은 시간: 30.0초",
        font=("맑은 고딕", 12, "bold"),
        fg="#D9534F",
        bg="#FFF8EE",
    )
    make_timer_label.pack(pady=(55, 10))

    make_title_label = tk.Label(
        make_frame,
        text="음료 제조 화면",
        font=("맑은 고딕", 24, "bold"),
        fg="#3B2314",
        bg="#FFF8EE",
    )
    make_title_label.pack(pady=(45, 15))

    make_sub_label = tk.Label(make_frame, text="", font=("맑은 고딕", 12), fg="#7F8C8D", bg="#FFF8EE")
    make_sub_label.pack(pady=5)

    current_ordered_menu = tk.StringVar(value="")

    def go_to_make_screen(menu_name):
        current_ordered_menu.set(menu_name)
        make_sub_label.config(text=f"손님 주문 내역: [ {menu_name} ]\n(담당3의 음료 제조 화면이 들어올 자리)")
        counter_frame.pack_forget()
        make_frame.pack(fill="both", expand=True)

    def complete_making():
        made_drink = current_ordered_menu.get()
        make_frame.pack_forget()
        counter_frame.pack(fill="both", expand=True)

        result = manager.serve_drink(made_drink)
        print("4번(돈 관리) 담당자에게 전달할 결과:", result)

    tk.Button(
        make_frame, text="제조 완성", font=("맑은 고딕", 15, "bold"),
        bg="#5CB85C", fg="white", width=20, height=2,
        command=complete_making
    ).pack(pady=45)

    manager = CustomerManager(
        canvas=canvas,
        bg_images=bg_images,
        customer_images=customer_imgs,
        on_make_click_callback=go_to_make_screen,
        on_money_change_callback=update_money_display,
        cust_pos=(260, 228),
        bubble_offset=(185, -105),
        make_btn_image=make_btn_img,
        make_btn_pos=(685, 430),
    )

    def game_loop():
        unlocked = get_unlocked_menus(test_machine_level.get())
        timeout_res = manager.update(unlocked, dt=0.1)

        if manager.current_customer and manager.current_customer.status == "waiting":
            if manager.is_bonus_time:
                make_timer_label.config(text="🔥 BONUS TIME 중! (타이머 정지)", fg="#FF6B00")
            else:
                make_timer_label.config(
                    text=f"⏱ 남은 시간: {manager.current_customer.patience:.1f}초",
                    fg="#D9534F"
                )

        if timeout_res:
            make_frame.pack_forget()
            counter_frame.pack(fill="both", expand=True)
            print("시간 초과 실패:", timeout_res)

        root.after(100, game_loop)

    game_loop()
    root.mainloop()