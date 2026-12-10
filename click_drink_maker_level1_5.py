import tkinter as tk
from tkinter import ttk, messagebox
from PIL import Image, ImageTk
from pathlib import Path


# --------------------------------------------------
# 카페 운영 게임 - 통합 음료 제조 시스템 (1~5단계)
#
# 필요한 이미지:
# make1.png, make2.png, make3.png
# make4.webp 또는 make4.png
# make5.webp 또는 make5.png
# recipe.webp 또는 recipe.png
#
# 설치: pip install pillow
# --------------------------------------------------

ASSET_DIR = Path(__file__).resolve().parent / "images" / "ui"
IMAGE_SIZE = (880, 420)
BONUS_TIME_REWARD_ADD = 500

# --------------------------------------------------
# 메뉴 및 레시피
# --------------------------------------------------

DRINK_RECIPES = {

    # 1레벨
    "에스프레소": {
        "level": 1, "price": 1000,
        "ingredients": ["에스프레소"]
    },
    "따뜻한 아메리카노": {
        "level": 1, "price": 2000,
        "ingredients": ["에스프레소", "물"]
    },
    "아이스 아메리카노": {
        "level": 1, "price": 2000,
        "ingredients": ["에스프레소", "물", "얼음"]
    },

    # 2레벨
    "따뜻한 바닐라라떼": {
        "level": 2, "price": 3500,
        "ingredients": ["에스프레소", "우유", "바닐라 시럽"]
    },
    "아이스 바닐라라떼": {
        "level": 2, "price": 3500,
        "ingredients": ["에스프레소", "우유", "얼음", "바닐라 시럽"]
    },
    "따뜻한 카페라떼": {
        "level": 2, "price": 3000,
        "ingredients": ["에스프레소", "우유"]
    },
    "아이스 카페라떼": {
        "level": 2, "price": 3000,
        "ingredients": ["에스프레소", "우유", "얼음"]
    },

    # 3레벨 - 과일별 구분
    "딸기 에이드": {
        "level": 3, "price": 4000,
        "ingredients": ["탄산수", "딸기", "얼음"]
    },
    "블루베리 에이드": {
        "level": 3, "price": 4000,
        "ingredients": ["탄산수", "블루베리", "얼음"]
    },
    "레몬 에이드": {
        "level": 3, "price": 4000,
        "ingredients": ["탄산수", "레몬", "얼음"]
    },

    # 4레벨
    "딸기 스무디": {
        "level": 4, "price": 5000,
        "ingredients": ["믹서기 블렌딩", "우유", "딸기", "얼음"]
    },
    "블루베리 스무디": {
        "level": 4, "price": 5000,
        "ingredients": ["믹서기 블렌딩", "우유", "블루베리", "얼음"]
    },
    "망고 스무디": {
        "level": 4, "price": 5000,
        "ingredients": ["믹서기 블렌딩", "우유", "망고", "얼음"]
    },

    # 5레벨
    "밀크티": {
        "level": 5, "price": 6000,
        "ingredients": ["펄", "우유", "얼음"]
    },
}


# --------------------------------------------------
# 이미지 클릭 영역
# 원본 이미지 기준 1377 x 768
# --------------------------------------------------

CLICK_AREAS = {

    # 1레벨
    1: [
        (150, 285, 420, 575, "에스프레소"),
        (425, 270, 580, 585, "물"),
        (1070, 350, 1270, 575, "얼음"),
    ],

    # 2레벨
    2: [
        (150, 285, 420, 575, "에스프레소"),
        (425, 270, 580, 585, "물"),
        (1070, 350, 1270, 575, "얼음"),
        (850, 300, 970, 575, "바닐라 시럽"),
        (965, 350, 1070, 575, "우유"),
    ],

    # 3레벨
    3: [
        (150, 285, 420, 575, "에스프레소"),
        (425, 270, 580, 585, "물"),
        (1070, 350, 1270, 575, "얼음"),
        (850, 300, 970, 575, "바닐라 시럽"),
        (965, 350, 1070, 575, "우유"),
        (250, 55, 440, 260, "탄산수"),

        # 과일별 클릭 영역
        (760, 45, 877, 250, "딸기"),
        (878, 45, 994, 250, "레몬"),
        (995, 45, 1110, 250, "블루베리"),
    ],

    # 4레벨
    4: [
        (150, 285, 420, 575, "에스프레소"),
        (425, 270, 610, 585, "물"),
        (650, 275, 835, 575, "믹서기 블렌딩"),
        (850, 300, 970, 575, "바닐라 시럽"),
        (965, 350, 1070, 575, "우유"),
        (1070, 350, 1270, 575, "얼음"),
        (760, 145, 930, 245, "딸기"),
        (945, 145, 1110, 245, "블루베리"),
        (1020, 45, 1195, 145, "망고"),
        (250, 75, 440, 250, "탄산수"),
        (850, 45, 1015, 145, "레몬"),
    ],

    # 5레벨
    5: [
        (150, 285, 420, 575, "에스프레소"),
        (425, 270, 610, 585, "물"),
        (250, 75, 440, 250, "탄산수"),
        (450, 75, 590, 250, "펄"),
        (650, 275, 835, 575, "믹서기 블렌딩"),
        (850, 300, 970, 575, "바닐라 시럽"),
        (965, 350, 1070, 575, "우유"),
        (1070, 350, 1270, 575, "얼음"),
        (760, 145, 930, 245, "딸기"),
        (945, 145, 1110, 245, "블루베리"),
        (850, 45, 1015, 145, "레몬"),
        (1020, 45, 1195, 145, "망고"),
    ],
}


# 컵 클릭 영역
CUP_AREA = (560, 555, 810, 768)

# 레시피 메모 클릭 영역
RECIPE_AREA = (1220, 165, 1365, 310)


class ClickDrinkMaker:

    def __init__(self, root, shop_level=1, order=None,
                 on_back=None, on_complete=None, is_bonus_time=False):

        self.root = root
        self.shop_level = max(1, min(5, int(shop_level)))

        self.order = order
        self.on_back = on_back
        self.on_complete = on_complete
        self.is_bonus_time = bool(is_bonus_time)

        self.selected_ingredients = []

        self.selected_drink = (
            order if order in self.available_menu() else None
        )

        self.completed = False
        self.pearl_extra_var = tk.BooleanVar(value=False)

        self.root.configure(bg="#4b2b1c")

        self.images = {}
        self.background = None
        self.recipe_photo = None

        self.build_ui()
        self.load_images()
        self.refresh_menu()
        self.draw_scene()

    # --------------------------------------------------
    # 레벨별 메뉴
    # --------------------------------------------------

    def available_menu(self):

        return [
            name for name, data in DRINK_RECIPES.items()
            if data["level"] <= self.shop_level
        ]

    # --------------------------------------------------
    # 화면 구성
    # --------------------------------------------------

    def build_ui(self):

        top = tk.Frame(self.root, bg="#4b2b1c")
        top.pack(fill="x", padx=10, pady=8)

        tk.Label(
            top,
            text=f"가게 레벨: Lv.{self.shop_level}",
            bg="#4b2b1c",
            fg="#fff0cf",
            font=("맑은 고딕", 13, "bold")
        ).pack(side="left")

        tk.Label(
            top,
            text="제조할 메뉴:",
            bg="#4b2b1c",
            fg="white",
            font=("맑은 고딕", 11)
        ).pack(side="left", padx=(20, 5))

        self.menu_var = tk.StringVar()

        self.menu_box = ttk.Combobox(
            top,
            textvariable=self.menu_var,
            state="readonly",
            width=22
        )

        self.menu_box.pack(side="left")
        self.menu_box.bind(
            "<<ComboboxSelected>>",
            self.menu_changed
        )

        self.canvas = tk.Canvas(
            self.root,
            width=IMAGE_SIZE[0],
            height=IMAGE_SIZE[1],
            highlightthickness=0,
            bg="#3b2418"
        )

        self.canvas.pack(padx=10, pady=4)
        self.canvas.bind("<Button-1>", self.handle_click)

        bottom = tk.Frame(self.root, bg="#4b2b1c")
        bottom.pack(fill="x", padx=10, pady=8)

        self.status = tk.Label(
            bottom,
            text="배경 속 재료를 클릭해서 선택하세요. 컵을 누르면 제조됩니다.",
            bg="#4b2b1c",
            fg="#fff0cf",
            font=("맑은 고딕", 10),
            anchor="w"
        )

        self.status.pack(fill="x")

        self.ingredient_text = tk.Label(
            bottom,
            text="선택한 재료: 없음",
            bg="#4b2b1c",
            fg="white",
            font=("맑은 고딕", 11),
            anchor="w"
        )

        self.ingredient_text.pack(fill="x", pady=3)

        # 5레벨 펄 추가 옵션
        if self.shop_level >= 5:

            tk.Checkbutton(
                bottom,
                text="펄 추가 (+1,000원)",
                variable=self.pearl_extra_var,
                bg="#4b2b1c",
                fg="#fff0cf",
                selectcolor="#6b4028",
                activebackground="#4b2b1c",
                activeforeground="#fff0cf",
                font=("맑은 고딕", 10)
            ).pack(anchor="w", pady=2)

        buttons = tk.Frame(bottom, bg="#4b2b1c")
        buttons.pack(fill="x", pady=4)

        tk.Button(
            buttons,
            text="재료 초기화",
            command=self.reset_ingredients
        ).pack(side="left")

        tk.Button(
            buttons,
            text="레시피 보기",
            command=self.show_recipe
        ).pack(side="left", padx=6)

        tk.Button(
            buttons,
            text="돌아가기",
            command=self.go_back
        ).pack(side="right")

    # --------------------------------------------------
    # 이미지 파일 찾기
    # --------------------------------------------------

    def find_image_file(self, candidates):

        for filename in candidates:

            path = ASSET_DIR / filename

            if path.exists():
                return path

        return None

    # --------------------------------------------------
    # 이미지 불러오기
    # --------------------------------------------------

    def load_images(self):

        stage = self.shop_level

        image_candidates = {
            1: ["make1.PNG"],
            2: ["make2.PNG"],
            3: ["make3.PNG"],
            4: ["make4.PNG"],
            5: ["make5.PNG"],
        }

        image_path = self.find_image_file(
            image_candidates[stage]
        )

        if image_path is None:

            messagebox.showerror(
                "이미지 오류",
                f"{image_candidates[stage][0]} 파일을 찾을 수 없습니다."
            )

            raise FileNotFoundError(
                image_candidates[stage][0]
            )

        try:

            img = Image.open(image_path).convert("RGBA")

            img = img.resize(
                IMAGE_SIZE,
                Image.Resampling.LANCZOS
            )

            self.background = ImageTk.PhotoImage(img)

        except Exception as e:

            messagebox.showerror(
                "이미지 오류",
                f"{image_path.name}을 불러올 수 없습니다.\n{e}"
            )

            raise

        recipe_path = self.find_image_file(
            ["recipe.png"]
        )

        try:

            if recipe_path:

                recipe = Image.open(
                    recipe_path
                ).convert("RGBA")

                recipe.thumbnail(
                    (1000, 650),
                    Image.Resampling.LANCZOS
                )

                self.recipe_photo = ImageTk.PhotoImage(recipe)

            else:

                self.recipe_photo = None

        except Exception:

            self.recipe_photo = None

    # --------------------------------------------------
    # 메뉴 갱신
    # --------------------------------------------------

    def refresh_menu(self):

        menus = self.available_menu()

        self.menu_box["values"] = menus

        if self.order in menus:

            self.menu_var.set(self.order)

        elif menus:

            self.menu_var.set(menus[0])

        self.selected_drink = self.menu_var.get() or None

    def menu_changed(self, _event=None):

        self.selected_drink = self.menu_var.get()

        self.reset_ingredients()
        self.pearl_extra_var.set(False)

        self.status.config(
            text=f"{self.selected_drink} 제조를 시작하세요."
        )

    # --------------------------------------------------
    # 배경 표시
    # --------------------------------------------------

    def draw_scene(self):

        self.canvas.delete("all")

        self.canvas.create_image(
            0, 0,
            image=self.background,
            anchor="nw"
        )

        if self.order:

            self.status.config(
                text=f"손님 주문: {self.order} | 재료를 클릭하고 컵을 눌러 제조하세요."
            )

    # --------------------------------------------------
    # 이미지 클릭 처리
    # --------------------------------------------------

    def handle_click(self, event):

        if self.completed:
            return

        ox = event.x * (1377 / IMAGE_SIZE[0])
        oy = event.y * (768 / IMAGE_SIZE[1])

        # 레시피 메모 클릭
        x1, y1, x2, y2 = RECIPE_AREA

        if x1 <= ox <= x2 and y1 <= oy <= y2:

            self.show_recipe()
            return

        # 컵 클릭
        x1, y1, x2, y2 = CUP_AREA

        if x1 <= ox <= x2 and y1 <= oy <= y2:

            self.make_drink()
            return

        # 재료 클릭
        for x1, y1, x2, y2, ingredient in CLICK_AREAS[self.shop_level]:

            if x1 <= ox <= x2 and y1 <= oy <= y2:

                self.add_ingredient(ingredient)
                return

    # --------------------------------------------------
    # 재료 선택
    # --------------------------------------------------

    def add_ingredient(self, ingredient):

        if ingredient in self.selected_ingredients:

            self.status.config(
                text=f"{ingredient}은(는) 이미 선택했습니다."
            )

            return

        self.selected_ingredients.append(ingredient)

        self.update_ingredient_text()

        self.status.config(
            text=f"{ingredient} 선택 완료!"
        )

    def update_ingredient_text(self):

        text = ", ".join(
            self.selected_ingredients
        ) or "없음"

        self.ingredient_text.config(
            text=f"선택한 재료: {text}"
        )

    def reset_ingredients(self):

        self.selected_ingredients.clear()

        self.update_ingredient_text()

        self.status.config(
            text="재료를 초기화했습니다."
        )

    # --------------------------------------------------
    # 음료 제조
    # --------------------------------------------------

    def make_drink(self):

        if not self.selected_drink:

            messagebox.showwarning(
                "메뉴 선택",
                "먼저 제조할 음료를 선택하세요."
            )

            return

        if self.order and self.selected_drink != self.order:

            messagebox.showwarning(
                "주문 확인",
                f"손님 주문은 {self.order}입니다."
            )

            return

        recipe = DRINK_RECIPES[
            self.selected_drink
        ]["ingredients"]

        required = list(recipe)

        if sorted(self.selected_ingredients) == sorted(required):

            self.show_complete()

        else:

            missing = [
                item for item in required
                if item not in self.selected_ingredients
            ]

            extra = [
                item for item in self.selected_ingredients
                if item not in required
            ]

            message = "재료가 레시피와 다릅니다."

            if missing:

                message += "\n필요한 재료: " + ", ".join(missing)

            if extra:

                message += "\n잘못 선택한 재료: " + ", ".join(extra)

            messagebox.showwarning(
                "제조 실패",
                message
            )

            self.status.config(
                text="재료를 다시 확인하고 컵을 눌러주세요."
            )

    # --------------------------------------------------
    # 레시피 화면
    # --------------------------------------------------

    def show_recipe(self):

        if self.recipe_photo is None:

            messagebox.showerror(
                "오류",
                "recipe.webp 또는 recipe.png 파일을 찾을 수 없습니다."
            )

            return

        win = tk.Toplevel(self.root)

        win.title("메뉴 레시피 북")
        win.configure(bg="#3b2418")
        win.transient(self.root.winfo_toplevel())

        tk.Label(
            win,
            image=self.recipe_photo,
            bg="#3b2418"
        ).pack(padx=8, pady=8)

        tk.Button(
            win,
            text="닫기",
            command=win.destroy
        ).pack(pady=(0, 8))

    # --------------------------------------------------
    # 제조 완료 화면
    # --------------------------------------------------

    def show_complete(self):

        self.completed = True

        name = self.selected_drink
        base_price = DRINK_RECIPES[name]["price"]
        pearl_add = 1000 if (name == "밀크티" and self.pearl_extra_var.get()) else 0
        bonus_add = BONUS_TIME_REWARD_ADD if self.is_bonus_time else 0
        total_price = base_price + pearl_add + bonus_add

        win = tk.Toplevel(self.root)

        win.title("제조 완료")
        win.configure(bg="#fff0c4")
        win.geometry("430x270" if bonus_add > 0 else "430x235")
        win.transient(self.root)

        tk.Label(
            win,
            text=f"{name} 제조 완료!",
            font=("맑은 고딕", 19, "bold"),
            bg="#fff0c4",
            fg="#57351d"
        ).pack(pady=(22, 6))

        if bonus_add > 0:
            tk.Label(
                win,
                text="🔥 보너스 타임 적용! +500원 추가 지급",
                font=("맑은 고딕", 12, "bold"),
                bg="#ffe082",
                fg="#b83b00",
                padx=10,
                pady=4
            ).pack(pady=(2, 6))

        tk.Label(
            win,
            text=f"총 판매 금액: {total_price:,}원",
            font=("맑은 고딕", 13, "bold"),
            bg="#fff0c4",
            fg="#57351d"
        ).pack(pady=4)

        tk.Button(
            win,
            text="제조 완료",
            font=("맑은 고딕", 15, "bold"),
            bg="#ffcf36",
            fg="#57351d",
            width=18,
            height=2,
            command=lambda: self.finish(win, name, total_price)
        ).pack(pady=14)

    # --------------------------------------------------
    # 제조 완료 후 메인 화면 복귀
    # --------------------------------------------------

    def finish(self, window, name, price):

        window.destroy()

        if self.on_complete:

            self.on_complete(name, price)

        else:

            messagebox.showinfo(
                "완료",
                f"{name} 제조 완료!\n{price:,}원을 획득했습니다."
            )

            self.go_back()

    # --------------------------------------------------
    # 돌아가기
    # --------------------------------------------------

    def go_back(self):

        if self.on_back:

            self.on_back()

        else:

            self.root.destroy()


# --------------------------------------------------
# 단독 실행 테스트
# --------------------------------------------------

if __name__ == "__main__":

    root = tk.Tk()

    app = ClickDrinkMaker(
        root,
        shop_level=5,
        order=None
    )

    root.mainloop()