

# -----------------------------
# 음료 메뉴 및 레시피 데이터
# --------------------import tkinter as tk
from tkinter import messagebox---------

DRINKS = {
"아메리카노": {
"ingredients": ["에스프레소", "물"],
"price": 3000
},
"카페라떼": {
"ingredients": ["에스프레소", "우유"],
"price": 4000
},
"바닐라라떼": {
"ingredients": ["에스프레소", "우유", "바닐라시럽"],
"price": 4500
},
"초코라떼": {
"ingredients": ["우유", "초코시럽"],
"price": 4000
}
}

INGREDIENTS = [
"에스프레소",
"우유",
"물",
"바닐라시럽",
"초코시럽"
]

# -----------------------------
# 음료 제조 화면 클래스
# -----------------------------

class DrinkMakingScreen(tk.Frame):

def init(self, parent, on_back, on_complete):
super().init(parent, bg="#F5E6D3")

self.on_back = on_back
self.on_complete = on_complete

self.selected_drink = None
self.selected_ingredients = []

self.create_screen()

# 화면 구성
def create_screen(self):

# 제목
title = tk.Label(
self,
text="CAFE DRINK MAKING",
font=("맑은 고딕", 22, "bold"),
bg="#F5E6D3",
fg="#593D2B"
)
title.pack(pady=15)

# 메뉴 선택 영역
menu_frame = tk.LabelFrame(
self,
text="음료 메뉴 선택",
font=("맑은 고딕", 12),
bg="#FFF8EE",
padx=10,
pady=10
)
menu_frame.pack(pady=10)

for drink in DRINKS:
tk.Button(
menu_frame,
text=drink,
width=15,
height=2,
command=lambda d=drink: self.select_drink(d)
).pack(side="left", padx=5)

# 선택한 음료 표시
self.drink_label = tk.Label(
self,
text="제조할 음료를 선택하세요.",
font=("맑은 고딕", 14),
bg="#F5E6D3"
)
self.drink_label.pack(pady=10)

# 재료 선택 영역
ingredient_frame = tk.LabelFrame(
self,
text="재료 선택",
font=("맑은 고딕", 12),
bg="#FFF8EE",
padx=10,
pady=10
)
ingredient_frame.pack(pady=10)

for ingredient in INGREDIENTS:
tk.Button(
ingredient_frame,
text=ingredient,
width=12,
height=2,
command=lambda i=ingredient: self.add_ingredient(i)
).pack(side="left", padx=3, pady=5)

# 선택한 재료 표시
self.ingredient_label = tk.Label(
self,
text="선택한 재료: 없음",
font=("맑은 고딕", 12),
bg="#F5E6D3"
)
self.ingredient_label.pack(pady=15)

# 재료 초기화 버튼
tk.Button(
self,
text="재료 초기화",
width=15,
command=self.reset_ingredients
).pack(pady=5)

# 제조 버튼
tk.Button(
self,
text="음료 제조하기",
font=("맑은 고딕", 14, "bold"),
bg="#A66B45",
fg="white",
width=20,
height=2,
command=self.make_drink
).pack(pady=15)

# 돌아가기 버튼
tk.Button(
self,
text="메인 화면으로 돌아가기",
font=("맑은 고딕", 11),
command=self.go_back
).pack(pady=10)

# 음료 선택
def select_drink(self, drink):

self.selected_drink = drink
self.selected_ingredients = []

self.drink_label.config(
text=f"선택한 음료: {drink}"
)

self.update_ingredients()

# 재료 추가
def add_ingredient(self, ingredient):

if self.selected_drink is None:
messagebox.showwarning(
"알림",
"먼저 제조할 음료를 선택하세요."
)
return

self.selected_ingredients.append(ingredient)
self.update_ingredients()

# 선택한 재료 표시
def update_ingredients(self):

if self.selected_ingredients:
text = ", ".join(self.selected_ingredients)
else:
text = "없음"

self.ingredient_label.config(
text=f"선택한 재료: {text}"
)

# 재료 초기화
def reset_ingredients(self):

self.selected_ingredients = []
self.update_ingredients()

# 음료 제조 및 레시피 확인
def make_drink(self):

if self.selected_drink is None:
messagebox.showwarning(
"알림",
"먼저 음료를 선택하세요."
)
return

recipe = DRINKS[self.selected_drink]["ingredients"]

if sorted(self.selected_ingredients) == sorted(recipe):

drink_name = self.selected_drink
price = DRINKS[drink_name]["price"]

messagebox.showinfo(
"제조 성공",
f"{drink_name} 제조 완료!\n"
f"판매 금액: {price}원"
)

# 제조 완료 후 메인 화면으로 이동
self.on_complete(drink_name, price)

else:
messagebox.showerror(
"제조 실패",
"레시피가 올바르지 않습니다.\n"
"재료를 다시 확인해주세요."
)

self.reset_ingredients()

# 메인 화면으로 돌아가기
def go_back(self):
self.on_back()

# -----------------------------
# 메인 게임 화면
# -----------------------------

class CafeGame:

def init(self, root):

self.root = root
self.root.title("카페 운영 게임")
self.root.geometry("700x550")

self.money = 10000

self.show_main()

# 메인 화면 표시
def show_main(self):

self.clear_screen()

self.main_frame = tk.Frame(
self.root,
bg="#F5E6D3"
)
self.main_frame.pack(fill="both", expand=True)

tk.Label(
self.main_frame,
text="MY CAFE",
font=("맑은 고딕", 28, "bold"),
bg="#F5E6D3",
fg="#593D2B"
).pack(pady=50)

self.money_label = tk.Label(
self.main_frame,
text=f"보유 금액: {self.money}원",
font=("맑은 고딕", 15),
bg="#F5E6D3"
)
self.money_label.pack(pady=10)

tk.Button(
self.main_frame,
text="음료 제조하기",
font=("맑은 고딕", 16),
width=20,
height=2,
command=self.show_drink_screen
).pack(pady=30)

# 음료 제조 화면으로 이동
def show_drink_screen(self):

self.clear_screen()

self.drink_screen = DrinkMakingScreen(
self.root,
on_back=self.show_main,
on_complete=self.drink_complete
)

self.drink_screen.pack(
fill="both",
expand=True
)

# 제조 완료 처리
def drink_complete(self, drink_name, price):

self.money += price
self.show_main()

# 기존 화면 삭제
def clear_screen(self):

for widget in self.root.winfo_children():
widget.destroy()

# -----------------------------
# 게임 실행
# -----------------------------

if name == "main":

root = tk.Tk()
game = CafeGame(root)
root.mainloop()