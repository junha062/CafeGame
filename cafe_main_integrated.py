import math
import pygame
import os
import tkinter as tk
from PIL import Image, ImageTk, ImageSequence

# 조원들이 작성한 기능 불러오기
from customer import (
    CustomerManager,
    load_transparent_image,
    load_button_image,
    get_unlocked_menus
)
from click_drink_maker_level1_5 import ClickDrinkMaker
from upgrade import Money, Upgrade, UpgradePanel

# 현재 파이썬 파일이 저장된 폴더 경로 및 게임 화면 크기 설정
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WIDTH, HEIGHT = 900, 600


# 이미지 불러오기 및 크기 조절 함수
def load_image(filename, size):
    path = os.path.join(BASE_DIR, filename)
    if not os.path.exists(path):
        print(f"[이미지 없음] {path}")
        return None
    with Image.open(path) as img:
        return ImageTk.PhotoImage(img.convert('RGBA').resize(size, Image.Resampling.LANCZOS))


# 손님 이미지 배경 제거 및 크기 조절
def process_walk_image(img, height=95):
    img = img.convert('RGBA')

    # 흰색 배경 제거
    pixels = img.load()

    for y in range(img.height):
        for x in range(img.width):
            r, g, b, a = pixels[x, y]

            if r > 190 and g > 190 and b > 190:
                pixels[x, y] = (r, g, b, 0)

    # 불필요한 여백 제거
    bbox = img.getbbox()

    if bbox:
        img = img.crop(bbox)

    # 비율 유지 및 크기 조절
    width = int(img.width * height / img.height)

    img = img.resize(
        (width, height),
        Image.Resampling.LANCZOS
    )

    return ImageTk.PhotoImage(img)


# 손님 동작 이미지 불러오기
def load_walk_image(filename, height=95):
    path = os.path.join(BASE_DIR, filename)
    if not os.path.exists(path):
        print(f"[이미지 없음] {path}")
        return None

    with Image.open(path) as img:
        return process_walk_image(img, height)


# 손님 걷기 GIF 불러오기
def load_walk_gif(filename, height=95):
    path = os.path.join(BASE_DIR, filename)
    frames = []

    with Image.open(path) as gif:
        for frame in ImageSequence.Iterator(gif):
            frames.append(
                process_walk_image(frame, height)
            )

    return frames


# 카페 게임 전체를 관리하는 클래스 정의
class CafeApp:
    # 게임 초기 설정 및 필요한 객체 생성
    def __init__(self, root):
        self.root = root
        root.title('오늘의 카페')
        root.geometry(f'{WIDTH}x{HEIGHT}')
        root.resizable(False, False)
        # 돈 관리 및 업그레이드 객체 생성
        self.money = Money(0)
        self.upgrade = Upgrade()

        # 배경음악 설정 및 반복 재생
        pygame.mixer.init()
        bgm_path = os.path.join(BASE_DIR, 'sounds', 'back.mp3')
        if os.path.exists(bgm_path):
            pygame.mixer.music.load(bgm_path)
            pygame.mixer.music.set_volume(0.3)
            pygame.mixer.music.play(-1)

        # 클릭 효과음(click.mp3) 및 코인 효과음(coin.mp3) 불러오기
        self.click_sound = None
        click_path = os.path.join(BASE_DIR, 'sounds', 'click.mp3')
        if os.path.exists(click_path):
            try:
                self.click_sound = pygame.mixer.Sound(click_path)
                self.click_sound.set_volume(0.6)
            except Exception as e:
                print(f"[클릭 효과음 로드 실패] {click_path}: {e}")
        else:
            print(f"[클릭 효과음 없음] {click_path}")

        self.coin_sound = None
        coin_path = os.path.join(BASE_DIR, 'sounds', 'coin.mp3')
        if os.path.exists(coin_path):
            try:
                self.coin_sound = pygame.mixer.Sound(coin_path)
                self.coin_sound.set_volume(0.6)
            except Exception as e:
                print(f"[코인 효과음 로드 실패] {coin_path}: {e}")
        else:
            print(f"[코인 효과음 없음] {coin_path}")

        # 손님 관리 객체 및 게임 진행 상태 초기화
        self.manager = None
        self.saved_combo = 0
        self.saved_bonus_time = 0.0
        self.current_screen = 'start'
        self.ordered_menu = None
        self.last_manager_money = 0
        # 게임 내 날짜 및 시간 관리
        self.day = 1
        self.game_minutes = 6 * 60  # 오전 6시부터 시작
        self.time_count = 0
        self.time_label = None
        self.patience_label = None

        # 일일 정산 데이터
        self.daily_sales = 0
        self.daily_expenses = 0
        self.last_balance = self.money.balance

        # 시작 화면, 주문 화면, 카페 배경 이미지 불러오기
        self.images = {
            # 시작화면
            'start': load_image('images/background/open.png', (WIDTH, HEIGHT)),
            'title': load_walk_image('images/background/tittle.PNG', 250),
            # 버튼 화면
            'start_button': load_walk_image('images/background/button_ver1.png', 70),
            'exit_button': load_walk_image('images/background/button_ver3.png', 70),

            # 메인화면
            'main_backgrounds': [
                load_image('images/background/메인1.png', (WIDTH, HEIGHT)),
                load_image('images/background/메인2.png', (WIDTH, HEIGHT)),
                load_image('images/background/메인3.png', (WIDTH, HEIGHT)),
                load_image('images/background/메인4.png', (WIDTH, HEIGHT)),
                load_image('images/background/메인5.png', (WIDTH, HEIGHT)),
            ],

            'backgrounds': [
                load_image('images/background/order1.png', (WIDTH, 510)),
                load_image('images/background/order2.png', (WIDTH, 510)),
                load_image('images/background/order3.png', (WIDTH, 510)),
                load_image('images/background/order4.png', (WIDTH, 510)),
                load_image('images/background/order5.png', (WIDTH, 510)),
            ]
        }

        # 손님 걷기 애니메이션 (크기를 조금 더 키움)
        self.walk_images = load_walk_gif(
            'images/customer/walk_gif.gif', 125
        )

        # 손님 방향 전환 이미지
        self.turn_image = load_walk_image(
            'images/customer/walk4.png', 125
        )

        # 손님 주문 동작 이미지
        self.order_image = load_walk_image(
            'images/customer/walk5.png', 125
        )

        # 손님 이미지 불러오기 및 크기 조절 ('화가' 제외)
        self.customer_images = {}
        for name in ('할아버지', '학생', '직장인', 'customer1', 'customer2', 'customer3', 'customer4', 'customer5'):
            path = os.path.join(BASE_DIR, 'images', 'customer', name + '.PNG')
            self.customer_images[name] = load_transparent_image(path, (190, 230))
        # 게임 화면을 담을 Frame 생성 및 배치
        self.container = tk.Frame(root)
        self.container.pack(fill='both', expand=True)
        # 시작 화면 표시 및 게임 업데이트 예약
        self.show_start()
        self.root.after(100, self.game_loop)

    # 클릭 효과음 재생
    def play_click(self):
        if self.click_sound is not None:
            try:
                self.click_sound.play()
            except Exception:
                pass

    # 코인 효과음 재생
    def play_coin(self):
        if self.coin_sound is not None:
            try:
                self.coin_sound.play()
            except Exception:
                pass

    # 게임 시작 버튼 클릭 처리
    def handle_start_click(self):
        self.play_click()
        self.show_main()

    # 게임 종료 버튼 클릭 처리
    def handle_exit_click(self):
        self.play_click()
        self.root.after(120, self.root.destroy)

    # 날짜 및 시간 UI 생성
    def create_time_ui(self, parent):
        self.time_label = tk.Label(
            parent,
            bg='#FFF8EE',
            fg='#6B4226',
            font=('맑은 고딕', 16, 'bold'),
            width=10,
            relief='solid',
            bd=1
        )

        self.time_label.place(x=880, y=15, anchor='ne')
        self.update_time_ui()

    # 날짜 및 시간 UI 갱신
    def update_time_ui(self):
        hour = self.game_minutes // 60
        minute = self.game_minutes % 60

        if self.time_label is not None:
            if self.time_label.winfo_exists():
                self.time_label.config(
                    text=f'{self.day}일차\n{hour:02d}:{minute:02d}'
                )

    # 제조 화면용 타이머 UI 생성
    def create_patience_ui(self, parent):
        self.patience_label = tk.Label(
            parent,
            bg='#FFF8EE',
            fg='#B43B2A',
            font=('맑은 고딕', 13, 'bold'),
            width=12,
            relief='solid',
            bd=1
        )
        self.patience_label.place(x=880, y=82, anchor='ne')
        self.update_patience_ui()

    # CustomerManager 또는 current_customer에서 남은 인내심 시간(초) 추출
    def get_customer_patience_left(self):
        if not self.manager:
            return None

        targets = [self.manager]
        current_cust = getattr(self.manager, 'current_customer', None)
        if current_cust is not None:
            targets.append(current_cust)

        attr_names = (
            'patience_left',
            'remaining_time',
            'time_left',
            'patience',
            'timer',
            'wait_time_left'
        )

        for obj in targets:
            for attr in attr_names:
                val = getattr(obj, attr, None)
                if isinstance(val, (int, float)):
                    return max(0.0, float(val))
        return None

    # 제조 화면 타이머 UI 갱신
    def update_patience_ui(self):
        if self.patience_label is None or not self.patience_label.winfo_exists():
            return

        left = self.get_customer_patience_left()
        if left is None:
            self.patience_label.config(text='⏱️ --.-초')
        else:
            self.patience_label.config(text=f'⏱️ {left:.1f}초')

    # 기존 화면의 위젯 삭제 및 초기화
    def clear_screen(self):
        self.time_label = None
        self.patience_label = None
        for widget in self.container.winfo_children():
            widget.destroy()

    # 게임 시작 화면 구성
    def show_start(self):
        self.current_screen = 'start'
        self.clear_screen()
        frame = tk.Frame(self.container)
        frame.pack(fill='both', expand=True)
        canvas = tk.Canvas(frame, width=WIDTH, height=HEIGHT, highlightthickness=0)
        canvas.pack()
        # 시작화면 구성
        if self.images['start']:
            canvas.create_image(0, 0, anchor='nw',
                                image=self.images['start'])
        # 게임 이름(타이틀) 이미지 가운데 위쪽 배치
        if self.images['title']:
            canvas.create_image(450, 200, anchor='center',
                                image=self.images['title'], tags='title')
        # 버튼 구성
        if self.images['start_button']:
            canvas.create_image(450, 380,
                                image=self.images['start_button'],
                                tags='start_button')
        if self.images['exit_button']:
            canvas.create_image(450, 460,
                                image=self.images['exit_button'],
                                tags='exit_button')
        canvas.tag_bind('start_button', '<Button-1>',
                        lambda event: self.handle_start_click())
        canvas.tag_bind('exit_button', '<Button-1>',
                        lambda event: self.handle_exit_click())

    # 메인 화면 구성
    def show_main(self):
        self.current_screen = 'main'
        self.clear_screen()

        # 메인 화면 프레임 생성
        self.main_frame = tk.Frame(
            self.container, width=WIDTH, height=HEIGHT
        )
        self.main_frame.pack(fill='both', expand=True)

        # 메인 화면 캔버스 생성
        self.main_canvas = tk.Canvas(
            self.main_frame,
            width=WIDTH,
            height=HEIGHT,
            highlightthickness=0,
            bg='#F5E6D3'
        )
        self.main_canvas.pack()

        # 가게 확장 레벨에 따른 배경 이미지 선택
        idx = min(self.upgrade.expansion_level(), 4)
        bg = self.images['main_backgrounds'][idx]

        # 메인 화면 배경 이미지 표시
        if bg:
            self.main_canvas.create_image(
                0, 0, anchor='nw',
                image=bg, tags='main_background'
            )

        # 가게 확장 단계별 손님 등장 및 도착 좌표
        customer_positions = [
            ((280, 510), (430, 405)),  # 1단계
            ((280, 510), (430, 405)),  # 2단계
            ((280, 510), (430, 405)),  # 3단계
            ((300, 490), (390, 430)),  # 4단계
            ((300, 490), (390, 430))   # 5단계
        ]

        # 손님 등장 위치 및 목적지 설정
        start, target = customer_positions[idx]

        self.customer_x, self.customer_y = start
        self.target_x, self.target_y = target

        # 걷기 애니메이션 초기 설정
        self.walk_frame = 0
        self.walk_count = 0

        # 손님 이미지 생성
        self.walk_customer = self.main_canvas.create_image(
            self.customer_x,
            self.customer_y,
            anchor='s',
            image=self.walk_images[0],
            tags='walk_customer'
        )

        # 0.5초 후 손님 이동 시작
        self.root.after(500, self.move_customer)
        # 날짜 및 시간 표시
        self.create_time_ui(self.main_frame)

    # 메인 화면에서 손님 이동 및 걷기 애니메이션
    def move_customer(self):

        # 메인 화면이 아니면 이동 중지
        if self.current_screen != 'main':
            return

        # 손님의 이동 방향 및 남은 거리 계산
        dx = self.target_x - self.customer_x
        dy = self.target_y - self.customer_y
        distance = math.hypot(dx, dy)

        # 손님 이동 속도
        speed = 2

        # 카운터에 도착했을 경우
        if distance <= speed:

            self.main_canvas.coords(
                self.walk_customer,
                self.target_x,
                self.target_y
            )

            # 방향 전환 이미지 표시
            self.main_canvas.itemconfig(
                self.walk_customer,
                image=self.turn_image
            )

            # 주문 동작 실행
            self.root.after(400, self.customer_order)
            return

        # 손님 좌표 이동
        self.customer_x += dx / distance * speed
        self.customer_y += dy / distance * speed

        self.main_canvas.coords(
            self.walk_customer,
            self.customer_x,
            self.customer_y
        )

        # GIF 프레임 반복 변경
        self.walk_count += 1

        if self.walk_count % 3 == 0:

            self.walk_frame = (
                self.walk_frame + 1
            ) % len(self.walk_images)

            self.main_canvas.itemconfig(
                self.walk_customer,
                image=self.walk_images[self.walk_frame]
            )

        # 30ms마다 손님 이동 반복
        self.root.after(30, self.move_customer)

    # 손님 주문 동작 및 주문 화면 전환
    def customer_order(self):

        if self.current_screen != 'main':
            return

        # 주문하는 손님 이미지 표시
        self.main_canvas.itemconfig(
            self.walk_customer,
            image=self.order_image
        )

        # 주문 화면으로 전환
        self.root.after(
            800,
            lambda: self.show_game()
            if self.current_screen == 'main' else None
        )

    # 주문 화면 화면 구성
    def show_game(self):
        self.current_screen = 'game'
        self.clear_screen()
        self.game_frame = tk.Frame(self.container, width=WIDTH, height=HEIGHT)
        self.game_frame.pack(fill='both', expand=True)
        self.canvas = tk.Canvas(self.game_frame, width=WIDTH, height=510, highlightthickness=0,
                                bg='#F5E6D3')
        self.canvas.place(x=0, y=0)
        self.draw_cafe_background()

        # 제조하러 가기 버튼 이미지 불러오기
        self.make_btn_image = load_button_image(
            os.path.join(BASE_DIR, 'images', 'background', 'makebutton.PNG'),
            size=(180, 58)
        )

        # 손님 관리 객체 생성 및 주문, 돈 관리 기능 연결
        self.manager = CustomerManager(
            canvas=self.canvas,
            bg_images=[None, None, None],
            customer_images=self.customer_images,
            on_make_click_callback=self.open_drink_screen,
            on_money_change_callback=self.sync_customer_money,
            cust_pos=(260, 235),
            bubble_offset=(185, -105),
            make_btn_image=self.make_btn_image,
            make_btn_pos=(750, 440)
        )

        # 손님 시스템과 메인 게임의 돈 정보 동기화
        self.manager.money = self.money.balance
        self.last_manager_money = self.money.balance

        # 이전 손님의 콤보 및 보너스 상태 복원
        self.manager.combo = self.saved_combo
        self.manager.bonus_time_left = self.saved_bonus_time
        self.manager.draw_bonus_banner()

        # 첫 번째 손님 생성
        self.manager.spawn_customer(
            get_unlocked_menus(self.upgrade.machine_level())
        )

        # 돈 및 업그레이드 관리 패널 생성
        self.panel = UpgradePanel(
            self.game_frame,
            self.money,
            self.upgrade,
            on_change=self.on_upgrade,
            on_click=self.play_click
        )
        self.panel.refresh()

        # 날짜 및 시간 표시
        self.create_time_ui(self.game_frame)

    # 카페 확장 레벨에 따라 배경 이미지 변경
    def draw_cafe_background(self):
        if not hasattr(self, 'canvas') or not self.canvas.winfo_exists():
            return
        self.canvas.delete('cafe_background')
        idx = min(self.upgrade.expansion_level(), 4)
        bg = self.images['backgrounds'][idx]
        if bg:
            item = self.canvas.create_image(0, 0, anchor='nw', image=bg, tags='cafe_background')
        else:
            item = self.canvas.create_rectangle(0, 0, WIDTH, 510, fill='#F5E6D3',
                                                outline='', tags='cafe_background')

        # 배경 이미지를 맨 뒤로 배치
        self.canvas.tag_lower(item)

    # 업그레이드 실행 후 화면 및 돈 정보 갱신
    def on_upgrade(self, facility_name):
        # 업그레이드 시 클릭 효과음 재생
        self.play_click()

        # 업그레이드 지출 기록
        spent = self.last_manager_money - self.money.balance

        if spent > 0:
            self.daily_expenses += spent

        if facility_name == '가게 확장':
            self.draw_cafe_background()

        self.manager.money = self.money.balance
        self.last_manager_money = self.money.balance
        self.panel.refresh()

    # 손님 시스템에서 변경된 돈을 메인 게임에 반영
    def sync_customer_money(self, new_amount):
        if self.current_screen == 'game' and hasattr(self, 'panel') and self.panel.winfo_exists():
            self.panel.refresh()

    # 제조 버튼 클릭 시 음료 제조 화면으로 이동
    def open_drink_screen(self, menu_name):
        if self.current_screen != 'game':
            return

        # 제조하러 가기 버튼 클릭 효과음 재생
        self.play_click()

        self.ordered_menu = menu_name
        self.current_screen = 'drink'
        self.game_frame.pack_forget()

        self.drink_frame = tk.Frame(self.container)
        self.drink_frame.pack(fill='both', expand=True)

        is_bonus = bool(
            (self.manager and self.manager.is_bonus_time)
            or self.saved_bonus_time > 0
        )

        self.drink_screen = ClickDrinkMaker(
            self.drink_frame,
            shop_level=self.upgrade.machine_level(),
            order=menu_name,
            on_back=self.return_to_game,
            on_complete=self.complete_drink,
            is_bonus_time=is_bonus
        )

        # 음료 제조 화면에서도 영업 시간 및 타이머 표시
        self.create_time_ui(self.drink_frame)
        self.create_patience_ui(self.drink_frame)

    # 음료 제조 화면에서 메인 게임 화면으로 복귀
    def return_to_game(self):
        self.patience_label = None
        self.drink_frame.destroy()
        self.game_frame.pack(fill='both', expand=True)
        self.current_screen = 'game'
        self.create_time_ui(self.game_frame)
        self.panel.refresh()

    # 음료 제조 완료 시 손님에게 음료 제공
    def complete_drink(self, drink_name, price):
        self.patience_label = None
        # 제조 완료 팝업에서 '제조 완료' 버튼 클릭 시 코인 효과음 재생
        self.play_coin()

        if self.manager:
            was_bonus = bool(self.manager.is_bonus_time or self.saved_bonus_time > 0)
            served_menu = (
                self.manager.current_customer.order.menu_name
                if self.manager.current_customer else drink_name
            )
            result = self.manager.serve_drink(drink_name)

            if result and result.get("success"):
                base_amt = int(result.get("base_reward", 0))
                bonus_amt = 500 if (was_bonus or result.get("bonus_add", 0) > 0) else 0
                final_earned = base_amt + bonus_amt

                already_added = int(result.get("earned", 0))
                diff = final_earned - already_added
                if diff != 0:
                    self.manager.money += diff

                if final_earned > 0:
                    self.money.sell(served_menu, final_earned, bonus=bonus_amt)
                    self.daily_sales += final_earned

            self.last_manager_money = self.money.balance

            # 콤보 및 보너스 상태 저장
            self.saved_combo = self.manager.combo
            self.saved_bonus_time = self.manager.bonus_time_left

            if hasattr(self, 'panel') and self.panel.winfo_exists():
                self.panel.refresh()

        # 영업 마감 시간 확인
        if self.game_minutes >= 18 * 60:
            self.show_result()
        else:
            self.show_main()

    # 일일 영업 정산 화면
    def show_result(self):

        self.current_screen = 'result'
        self.clear_screen()

        frame = tk.Frame(self.container, bg='#E6D2B6')
        frame.pack(fill='both', expand=True)

        # 정산 화면 제목
        tk.Label(
            frame,
            text=f'{self.day}일차 영업 정산',
            font=('맑은 고딕', 30, 'bold'),
            bg='#E6D2B6',
            fg='#6B4226'
        ).pack(pady=(45, 10))

        # 영업시간 표시
        tk.Label(
            frame,
            text='06:00 ~ 18:00',
            font=('맑은 고딕', 15),
            bg='#E6D2B6'
        ).pack()

        # 오늘 순수익 계산
        profit = self.daily_sales - self.daily_expenses

        # 정산 항목
        results = [
            f'오늘 총매출 : {self.daily_sales:,}원',
            f'업그레이드 지출 : {self.daily_expenses:,}원',
            f'오늘 순수익 : {profit:,}원',
            f'현재 보유 금액 : {self.money.balance:,}원'
        ]

        # 정산 결과 표시
        for result in results:
            tk.Label(
                frame,
                text=result,
                font=('맑은 고딕', 20),
                bg='#E6D2B6',
                fg='#6B4226'
            ).pack(pady=12)

        # 다음 날 시작 버튼
        tk.Button(
            frame,
            text='다음 날 시작',
            font=('맑은 고딕', 16),
            bg='#8B5A2B',
            fg='white',
            command=self.next_day
        ).pack(pady=10)

        # 게임 종료 버튼
        tk.Button(
            frame,
            text='게임 종료',
            font=('맑은 고딕', 16),
            command=self.root.destroy
        ).pack()

    # 다음 날 영업 시작
    def next_day(self):

        # 영업 일차 증가
        self.day += 1

        # 오전 6시로 시간 초기화
        self.game_minutes = 6 * 60
        self.time_count = 0

        # 일일 정산 데이터 초기화
        self.daily_sales = 0
        self.daily_expenses = 0

        # 메인 화면으로 이동
        self.show_main()

    # 게임 진행 및 시간 관리
    def game_loop(self):

        # 영업 중 시간 흐름
        if self.current_screen in ('main', 'game', 'drink'):
            self.time_count += 1

            if self.time_count >= 3:
                self.time_count = 0

                if self.game_minutes < 18 * 60:
                    self.game_minutes += 1

                self.update_time_ui()

            # 18시 영업 마감
            if self.game_minutes >= 18 * 60:

                # 음료 제조 중이 아니라면 정산 화면 이동
                if self.current_screen != 'drink':
                    self.show_result()

        # 기존 손님 시스템
        if self.current_screen in ('game', 'drink') and self.manager:
            result = self.manager.update(
                get_unlocked_menus(self.upgrade.machine_level()),
                dt=0.1
            )

            if self.current_screen == 'drink':
                self.update_patience_ui()

            if result and result.get('reason') == 'timeout':
                # 주문 실패 시 콤보 및 보너스 초기화
                self.saved_combo = 0
                self.saved_bonus_time = 0.0
                self.manager.combo = 0
                self.manager.bonus_time_left = 0.0
                self.patience_label = None

                # 음료 제조 화면이 열려 있다면 닫고 메인 화면으로 이동
                if hasattr(self, 'drink_frame') and self.drink_frame.winfo_exists():
                    self.drink_frame.destroy()
                self.current_screen = 'reaction'
                self.root.after(1000, self.show_main)

        self.root.after(100, self.game_loop)


def main():
    root = tk.Tk()
    CafeApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()