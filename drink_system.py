
import tkinter as tk
from tkinter import messagebox
import random


# =====================================
# 1. 레벨별 메뉴 이름
# =====================================

LEVEL_MENUS = {
    1: [
        "에스프레소",
        "따뜻한 아메리카노",
        "아이스 아메리카노"
    ],

    2: [
        "따뜻한 바닐라라떼",
        "아이스 바닐라라떼",
        "따뜻한 카페라떼",
        "아이스 카페라떼"
    ],

    3: [
        "딸기 에이드",
        "블루베리 에이드",
        "레몬 에이드"
    ],

    4: [
        "딸기 스무디",
        "블루베리 스무디",
        "망고 스무디"
    ],

    5: [
        "밀크티"
    ]
}


# =====================================
# 2. 음료 레시피 및 가격
# =====================================

DRINKS = {

    # LEVEL 1
    "에스프레소": {
        "level": 1,
        "price": 1000,
        "ingredients": ["에스프레소"]
    },

    "따뜻한 아메리카노": {
        "level": 1,
        "price": 2000,
        "ingredients": ["에스프레소", "물"]
    },

    "아이스 아메리카노": {
        "level": 1,
        "price": 2000,
        "ingredients": ["에스프레소", "물", "얼음"]
    },

    # LEVEL 2
    "따뜻한 카페라떼": {
        "level": 2,
        "price": 3000,
        "ingredients": ["에스프레소", "우유"]
    },

    "아이스 카페라떼": {
        "level": 2,
        "price": 3000,
        "ingredients": ["에스프레소", "우유", "얼음"]
    },

    "따뜻한 바닐라라떼": {
        "level": 2,
        "price": 3500,
        "ingredients": [
            "에스프레소", "우유", "바닐라 시럽"
        ]
    },

    "아이스 바닐라라떼": {
        "level": 2,
        "price": 3500,
        "ingredients": [
            "에스프레소", "우유", "얼음", "바닐라 시럽"
        ]
    },

    # LEVEL 3
    "딸기 에이드": {
        "level": 3,
        "price": 4000,
        "ingredients": ["탄산수", "딸기", "얼음"]
    },

    "블루베리 에이드": {
        "level": 3,
        "price": 4000,
        "ingredients": ["탄산수", "블루베리", "얼음"]
    },

    "레몬 에이드": {
        "level": 3,
        "price": 4000,
        "ingredients": ["탄산수", "레몬", "얼음"]
    },

    # LEVEL 4
    "딸기 스무디": {
        "level": 4,
        "price": 5000,
        "ingredients": [
            "믹서기 블렌딩", "우유", "딸기", "얼음"
        ]
    },

    "블루베리 스무디": {
        "level": 4,
        "price": 5000,
        "ingredients": [
            "믹서기 블렌딩", "우유", "블루베리", "얼음"
        ]
    },

    "망고 스무디": {
        "level": 4,
        "price": 5000,
        "ingredients": [
            "믹서기 블렌딩", "우유", "망고", "얼음"
        ]
    },

    # LEVEL 5
    "밀크티": {
        "level": 5,
        "price": 6000,
        "ingredients": ["펄", "우유", "얼음"]
    }
}


# =====================================
# 3. 레벨별 주문 메뉴 가져오기
# =====================================

def get_available_drinks(shop_level):

    available = []

    for level, menus in LEVEL_MENUS.items():

        if level <= shop_level:
            available.extend(menus)

    return available


# =====================================
# 4. 손님 랜덤 주문 생성
# =====================================

def generate_random_order(shop_level):

    menus = get_available_drinks(shop_level)

    return random.choice(menus)


# =====================================
# 5. 음료 제조 시스템
# =====================================

class DrinkSystem:

    def __init__(self, parent, on_back,
                 on_complete, shop_level=1, order=None):

        self.parent = parent
        self.on_back = on_back
        self.on_complete = on_complete

        self.shop_level = shop_level
        self.order = order

        self.selected_drink = None
        self.selected_ingredients = []

        self.available_drinks = get_available_drinks(
            shop_level
        )

        self.frame = tk.Frame(
            parent,
            bg="#F5E6D3"
        )

        # 제조 완료 상태
        self.completed = False

        # 이미지 불러오기
        self.load_images()

        self.create_screen()

    # ---------------------------------
    # 이미지 불러오기
    # ---------------------------------

    def load_images(self):

        try:
            self.recipe_image = tk.PhotoImage(
                file="recipe.png"
            )

            self.recipe_image = self.recipe_image.subsample(
                2, 2
            )

        except tk.TclError:
            self.recipe_image = None

        try:
            self.complete_image = tk.PhotoImage(
                file="nextbutton.png"
            )

            self.complete_image = self.complete_image.subsample(
                4, 4
            )

        except tk.TclError:
            self.complete_image = None

    # ---------------------------------
    # 화면 구성
    # ---------------------------------

    def create_screen(self):

        tk.Label(
            self.frame,
            text=f"음료 제조 LEVEL {self.shop_level}",
            font=("맑은 고딕", 22, "bold"),
            bg="#F5E6D3",
            fg="#593D2B"
        ).pack(pady=10)

        # 손님 주문 표시
        if self.order:

            tk.Label(
                self.frame,
                text=f"손님 주문 : {self.order}",
                font=("맑은 고딕", 15, "bold"),
                bg="#F5E6D3",
                fg="#A0522D"
            ).pack(pady=5)

        # 레시피 버튼
        if self.recipe_image:

            tk.Button(
                self.frame,
                image=self.recipe_image,
                command=self.show_recipe,
                bd=0,
                bg="#F5E6D3"
            ).pack(pady=5)

        else:

            tk.Button(
                self.frame,
                text="레시피 보기",
                command=self.show_recipe
            ).pack(pady=5)

        # 메뉴 영역
        menu_frame = tk.LabelFrame(
            self.frame,
            text="음료 메뉴",
            font=("맑은 고딕", 12),
            bg="#FFF8EE",
            padx=10,
            pady=10
        )

        menu_frame.pack(pady=10)

        for name in self.available_drinks:

            data = DRINKS[name]

            tk.Button(
                menu_frame,
                text=f"{name}\n{data['price']}원",
                width=16,
                height=2,
                command=lambda n=name: self.select_drink(n)
            ).pack(side="left", padx=3, pady=3)

        # 선택한 음료
        self.drink_label = tk.Label(
            self.frame,
            text="제조할 음료를 선택하세요.",
            font=("맑은 고딕", 13),
            bg="#F5E6D3"
        )

        self.drink_label.pack(pady=10)

        # 재료 영역
        ingredient_frame = tk.LabelFrame(
            self.frame,
            text="재료 선택",
            font=("맑은 고딕", 12),
            bg="#FFF8EE",
            padx=10,
            pady=10
        )

        ingredient_frame.pack(pady=5)

        ingredients = set()

        for name in self.available_drinks:

            ingredients.update(
                DRINKS[name]["ingredients"]
            )

        for ingredient in sorted(ingredients):

            tk.Button(
                ingredient_frame,
                text=ingredient,
                width=13,
                height=2,
                command=lambda i=ingredient: self.add_ingredient(i)
            ).pack(side="left", padx=3, pady=3)

        # 재료 표시
        self.ingredient_label = tk.Label(
            self.frame,
            text="선택한 재료 : 없음",
            font=("맑은 고딕", 12),
            bg="#F5E6D3"
        )

        self.ingredient_label.pack(pady=10)

        # 초기화
        tk.Button(
            self.frame,
            text="재료 초기화",
            command=self.reset_ingredients
        ).pack(pady=5)

        # 제조 버튼
        self.make_button = tk.Button(
            self.frame,
            text="음료 제조하기",
            font=("맑은 고딕", 14, "bold"),
            bg="#A66B45",
            fg="white",
            width=20,
            height=2,
            command=self.make_drink
        )

        self.make_button.pack(pady=10)

        # 돌아가기
        self.back_button = tk.Button(
            self.frame,
            text="돌아가기",
            command=self.go_back
        )

        self.back_button.pack(pady=5)

    # ---------------------------------
    # 레시피 이미지 표시
    # ---------------------------------

    def show_recipe(self):

        if self.recipe_image is None:

            messagebox.showerror(
                "오류",
                "recipe.png 파일을 찾을 수 없습니다."
            )
            return

        window = tk.Toplevel(self.parent)
        window.title("메뉴 레시피")
        window.configure(bg="#FFF8EE")

        tk.Label(
            window,
            image=self.recipe_image,
            bg="#FFF8EE"
        ).pack(padx=10, pady=10)

        tk.Button(
            window,
            text="닫기",
            command=window.destroy
        ).pack(pady=5)

    # ---------------------------------
    # 음료 선택
    # ---------------------------------

    def select_drink(self, name):

        if self.completed:
            return

        if self.order and name != self.order:

            messagebox.showwarning(
                "주문 확인",
                f"손님 주문은 {self.order}입니다."
            )
            return

        self.selected_drink = name
        self.selected_ingredients = []

        self.drink_label.config(
            text=f"선택한 음료 : {name}"
        )

        self.update_ingredients()

    # ---------------------------------
    # 재료 추가
    # ---------------------------------

    def add_ingredient(self, ingredient):

        if self.completed:
            return

        if self.selected_drink is None:

            messagebox.showwarning(
                "알림",
                "먼저 음료를 선택하세요."
            )
            return

        self.selected_ingredients.append(ingredient)

        self.update_ingredients()

    # ---------------------------------
    # 재료 표시
    # ---------------------------------

    def update_ingredients(self):

        if self.selected_ingredients:

            text = ", ".join(
                self.selected_ingredients
            )

        else:
            text = "없음"

        self.ingredient_label.config(
            text=f"선택한 재료 : {text}"
        )

    # ---------------------------------
    # 재료 초기화
    # ---------------------------------

    def reset_ingredients(self):

        if self.completed:
            return

        self.selected_ingredients = []

        self.update_ingredients()

    # ---------------------------------
    # 음료 제조 및 레시피 확인
    # ---------------------------------

    def make_drink(self):

        if self.completed:
            return

        if self.selected_drink is None:

            messagebox.showwarning(
                "알림",
                "음료를 먼저 선택하세요."
            )
            return

        recipe = DRINKS[self.selected_drink]["ingredients"]

        if sorted(self.selected_ingredients) == sorted(recipe):

            self.completed = True

            self.show_complete()

        else:

            messagebox.showerror(
                "제조 실패",
                "재료가 레시피와 일치하지 않습니다.\n"
                "재료를 다시 확인해주세요."
            )

            self.reset_ingredients()

    # ---------------------------------
    # 제조 완료 이미지 표시
    # ---------------------------------

    def show_complete(self):

        # 기존 제조 화면 내용 제거
        for widget in self.frame.winfo_children():
            widget.destroy()

        tk.Label(
            self.frame,
            text=f"{self.selected_drink} 제조 성공!",
            font=("맑은 고딕", 22, "bold"),
            bg="#F5E6D3",
            fg="#593D2B"
        ).pack(pady=35)

        if self.complete_image:

            tk.Button(
                self.frame,
                image=self.complete_image,
                command=self.finish_order,
                bd=0,
                bg="#F5E6D3",
                activebackground="#F5E6D3"
            ).pack(pady=20)

        else:

            tk.Button(
                self.frame,
                text="제조 완료",
                font=("맑은 고딕", 18, "bold"),
                command=self.finish_order
            ).pack(pady=20)

    # ---------------------------------
    # 제조 완료 후 메인 화면 복귀
    # ---------------------------------

    def finish_order(self):

        name = self.selected_drink
        price = DRINKS[name]["price"]

        self.hide()

        self.on_complete(name, price)

    # ---------------------------------
    # 화면 표시
    # ---------------------------------

    def show(self):

        self.frame.pack(
            fill="both",
            expand=True
        )

    # ---------------------------------
    # 화면 숨기기
    # ---------------------------------

    def hide(self):

        self.frame.pack_forget()

    # ---------------------------------
    # 돌아가기
    # ---------------------------------

    def go_back(self):

        self.hide()
        self.on_back()
