import pygame
import os
import tkinter as tk              
from PIL import Image, ImageTk  

#조원들이 작성한 기능 불러오기
from customer import CustomerManager, load_transparent_image  
from drink_main_fixed import DrinkMakingScreen, DRINKS          
from upgrade import Money, Upgrade, UpgradePanel

#현재 파이썬 파일이 저장된 폴더 경로 및 게임 화면 크기 설정
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
WIDTH, HEIGHT = 900, 600

#이미지불러오기 및 크기 조절 함수 
def load_image(filename, size):
    path = os.path.join(BASE_DIR, filename)
    if not os.path.exists(path):
        print(f"[이미지 없음] {path}")
        return None
    with Image.open(path) as img:
        return ImageTk.PhotoImage(img.convert('RGBA').resize(size, Image.Resampling.LANCZOS))

#카페 게임 전체를 관리하는 클래스 정의 
class CafeApp:
    # 게임 초기 설정 및 필요한 객체 생성
    def __init__(self, root):
        self.root = root                      
        root.title('카페 운영 게임')
        root.geometry(f'{WIDTH}x{HEIGHT}')
        root.resizable(False, False)
        # 돈 관리 및 업그레이드 객체 생성
        self.money = Money(0)
        self.upgrade = Upgrade()

        # 배경음악 설정 및 반복 재생
        pygame.mixer.init()
        pygame.mixer.music.load(os.path.join(BASE_DIR, 'sounds','bgm.mp3'))
        pygame.mixer.music.set_volume(0.3)
        pygame.mixer.music.play(-1)
        
        # 손님 관리 객체 및 게임 진행 상태 초기화
        self.manager = None
        self.current_screen = 'start'
        self.ordered_menu = None
        self.last_manager_money = 0
        # 시작 화면, 주문 화면, 카페 배경 이미지 불러오기
        self.images = {
            'start': load_image('images/background/카페 시작화면.png', (WIDTH, HEIGHT)),
            'main':load_image('images/background/카페 시작화면.png', (WIDTH, HEIGHT)),
            'backgrounds': [
                load_image('images/background/배경.png', (WIDTH, 510)),
                load_image('images/background/배경이미지2.png', (WIDTH, 510)),
                load_image('images/background/배경이미지3.png', (WIDTH, 510)),
            ],
        }
         # 손님 이미지 불러오기 및 크기 조절
        self.customer_images = {}
        for name in ('화가', '할아버지', '학생', '직장인'):
            path = os.path.join(BASE_DIR, 'images', 'customer',name + '.PNG')
            self.customer_images[name] = load_transparent_image(path, (190, 230))
        # 게임 화면을 담을 Frame 생성 및 배치
        self.container = tk.Frame(root)
        self.container.pack(fill='both', expand=True)
        # 시작 화면 표시 및 게임 업데이트 예약
        self.show_start()
        self.root.after(100, self.game_loop)

    # 기존 화면의 위젯 삭제 및 초기화
    def clear_screen(self):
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
        
        # 시작 화면 배경 이미지 표시 (이미지가 없으면 기본 배경 표시)
        if self.images['start']:
            canvas.create_image(0, 0, anchor='nw', image=self.images['start'])
        else:
            canvas.configure(bg='#F5E6D3')
            canvas.create_text(450, 180, text='MY CAFE', font=('맑은 고딕', 36, 'bold'))
       
       # 게임 시작 및 종료 버튼 생성
        tk.Button(frame, text='게임 시작', font=('맑은 고딕', 20), bg='#4169E1', fg='white',
                  command=self.show_main).place(x=355, y=350, width=190)
        tk.Button(frame, text='게임 종료', font=('맑은 고딕', 20), bg='#4169E1', fg='white',
                  command=self.root.destroy).place(x=355, y=420, width=190)

        # 메인 카페 게임 화면 구성
    def show_main(self):
        self.current_screen = 'main'
        self.clear_screen()

        # 메인 화면 프레임 생성
        self.main_frame = tk.Frame(self.container, width=WIDTH, height=HEIGHT)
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

        # 메인 화면 배경 표시
        if self.images['main']:
            self.main_canvas.create_image(
                0, 0,
                anchor='nw',
                image=self.images['main']
            )

        # 주문 화면 이동 버튼 (임시 테스트용)
        tk.Button(
            self.main_frame,
            text='주문 화면 이동',
            font=('맑은 고딕', 12),
            command=self.show_game
        ).place(x=730, y=540)
     
     #  주문 화면 구성
    def show_game(self):
        self.current_screen = 'game'
        self.clear_screen()
        self.game_frame = tk.Frame(self.container, width=WIDTH, height=HEIGHT)
        self.game_frame.pack(fill='both', expand=True)
        self.canvas = tk.Canvas(self.game_frame, width=WIDTH, height=510, highlightthickness=0,
                                bg='#F5E6D3')
        self.canvas.place(x=0, y=0)
        self.draw_cafe_background()
        
        
        # 손님 시스템에서 사용하는 카운터 영역 생성
        self.canvas.create_rectangle(0, 380, WIDTH, 510, fill='#8B5A2B', outline='', tags='counter_rect')
        
        # 손님 관리 객체 생성 및 주문, 돈 관리 기능 연결
        self.manager = CustomerManager(
            canvas=self.canvas,
            bg_images=[None, None, None],  # 배경은 cafe_main에서 한 번만 그림
            customer_images=self.customer_images,
            on_bubble_click_callback=self.open_drink_screen,
            on_money_change_callback=self.sync_customer_money,
            cust_pos=(260, 275), bubble_offset=(185, -80),
        )


        # 손님 시스템과 메인 게임의 돈 정보 동기화
        self.manager.money = self.money.balance
        self.last_manager_money = self.money.balance
        
         # 첫 번째 손님 생성
        self.manager.spawn_customer(list(DRINKS))
        
        # 돈 및 업그레이드 관리 패널 생성
        self.panel = UpgradePanel(self.game_frame, self.money, self.upgrade,
                                  on_change=self.on_upgrade)
        self.panel.refresh()
        
        # 주문 안내 문구 표시
        tk.Label(self.game_frame, text='손님의 주문 말풍선을 클릭하세요',
                 bg='#FFF8EE', font=('맑은 고딕', 11)).place(x=615, y=60)

    # 카페 확장 레벨에 따라 배경 이미지 변경
    def draw_cafe_background(self):
        if not hasattr(self, 'canvas') or not self.canvas.winfo_exists():
            return
        self.canvas.delete('cafe_background')
        idx = min(self.upgrade.expansion_level(), 2)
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
        if facility_name == '가게 확장':
            self.draw_cafe_background()
        self.manager.money = self.money.balance
        self.last_manager_money = self.money.balance
        self.panel.refresh()

     # 손님 시스템에서 변경된 돈을 메인 게임에 반영
    def sync_customer_money(self, new_amount):
        # 손님 시스템의 금액 변화 중 증가한 금액만 수익으로 반영
        earned = new_amount - self.last_manager_money
        if earned > 0:
            self.money.earn(earned)
        self.last_manager_money = new_amount
        if self.current_screen == 'game':
            self.panel.refresh()

    # 손님의 주문 말풍선 클릭 시 음료 제조 화면으로 이동
    def open_drink_screen(self, menu_name):
        if self.current_screen != 'game':
            return
        self.ordered_menu = menu_name
        self.current_screen = 'drink'
        self.game_frame.pack_forget()
        frame = tk.Frame(self.container, bg='#F5E6D3')
        frame.pack(fill='both', expand=True)
        tk.Label(frame, text=f'손님 주문: {menu_name}', bg='#FFF8EE',
                 font=('맑은 고딕', 14, 'bold')).pack(pady=(12, 0))
        self.drink_frame = frame
        self.drink_screen = DrinkMakingScreen(frame, on_back=self.return_to_game,
                                              on_complete=self.complete_drink)
        self.drink_screen.pack(fill='both', expand=True)

     # 음료 제조 화면에서 메인 게임 화면으로 복귀
    def return_to_game(self):
        self.drink_frame.destroy()
        self.game_frame.pack(fill='both', expand=True)
        self.current_screen = 'game'
        self.panel.refresh()

     # 음료 제조 완료 시 손님에게 음료 제공
    def complete_drink(self, drink_name, price):

        # 손님 시스템에 제조 완료한 음료 전달
        # 보상 금액은 손님 시스템에서 계산하므로 중복 지급하지 않음
        if self.manager:
            self.manager.serve_drink(drink_name)
        self.return_to_game()

    # 게임 진행 상황 및 손님 주문 시간 업데이트
    def game_loop(self):
        if self.current_screen == 'game' and self.manager:
            # 업그레이드 창이 열려도 타이머는 진행합니다.
            result = self.manager.update(list(DRINKS), dt=0.1)
            if result and result.get('reason') == 'timeout':
                print('주문 시간 초과:', result)
        self.root.after(100, self.game_loop)


def main():
    root = tk.Tk()
    CafeApp(root)
    root.mainloop()


if __name__ == '__main__':
    main()
