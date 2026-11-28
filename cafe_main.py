import tkinter as tk 
from PIL import Image, ImageTk



def main():
   root = tk.Tk()      
   root.resizable(False,False)          
   cafe_level = 1
   
   root.title("카페 운영 게임") 
   screen = tk.Canvas(root, width= 900, height=600)
   screen.pack()
   
   files ={ "startpage" : "카페 시작화면.png",
             "background" : "배경.png",
             "background2" : "배경이미지2.png",
             "background3" : "배경이미지3.png",
             "orderpage" : "주문화면.png"
            

   }

   images ={}

   for name,file in files.items():
      image = Image.open(file)
      image = image.resize((900, 600))
      images[name]=ImageTk.PhotoImage(image)


   def click_btn(button):
         if button == "start":
            game_screen()
         elif button == "order":
            order_screen()


   
   
   start_button = tk.Button(text="게임 시작", 
                            font=("Times New Roman", 20), 
                            command=lambda: click_btn("start"), 
                            fg ="White",
                            bg = "Blue")
   
   
   exit_button = tk.Button(text="게임 종료", font=("Times New Roman", 20),
                           command=root.destroy,
                            fg ="White",
                            bg = "Blue")
   
   order_button = tk.Button(text="주문", 
                            font=("Times New Roman", 20),
                            command=lambda: click_btn("order"),
                              fg ="White",
                              bg = "Blue")
   
  
   
   




   def start_screen():
     
      screen.delete("all")
      screen.create_image(0, 0, image =images["startpage"],anchor="nw")
      
      start_button.place(x=350, y=350)
      exit_button.place(x=350, y=420)
      

         



   def game_screen():
      start_button.place_forget()
      exit_button.place_forget()
     
      screen.delete("all")
      if cafe_level == 1:
        
         
         screen.create_image(0, 0, image =images["background"],anchor="nw")

      elif cafe_level == 2:
         

         screen.create_image(0, 0, image =images["background2"],anchor="nw")  
      elif cafe_level == 3:
         
         screen.create_image(0, 0, image =images["background3"],anchor="nw")    
        
      
      order_button.place(x=500, y=150)
      
      ## 이미지 확정시 나중에 손님 및 버튼 이미지 표시예정

   def order_screen():
       ##주문화면은 임시이며 3번담당과 조율해 완성예정
      order_button.place_forget()
      screen.delete("all")
      screen.create_image(0, 0, image =images["orderpage"],anchor="nw")  
   start_screen()
   root.mainloop()         
main()
