import tkinter as tk
from tkinter import messagebox

class MissionaryCannibalGame:
    def __init__(self, root):
        self.root = root
        self.root.title("مسئله آدم و آدم‌خوار - نسخه اصلاح‌شده")
        self.root.resizable(False, False)

        # --- متغیرهای حالت بازی ---
        self.left_m = 3
        self.left_c = 3
        self.right_m = 0
        self.right_c = 0
        self.boat_side = 'left'  # 'left' or 'right'
        self.selected_passengers = [] # لیستی برای نگهداری نوع مسافران انتخاب شده ('M' یا 'C')
        self.selected_circle_ids = [] # لیستی برای نگهداری آیدی دایره‌های انتخاب شده روی ساحل

        # --- تنظیمات رابط گرافیکی ---
        self.setup_ui()
        self.update_display()

    def setup_ui(self):
        # فریم اصلی
        main_frame = tk.Frame(self.root, padx=10, pady=10)
        main_frame.pack()

        # برچسب وضعیت بازی
        self.status_label = tk.Label(main_frame, text="شروع بازی! روی افراد برای سوار شدن کلیک کنید.", font=("Arial", 12), fg="blue")
        self.status_label.grid(row=0, column=0, columnspan=3, pady=5)

        # بوم اصلی برای رسم بازی
        self.canvas = tk.Canvas(main_frame, width=700, height=300, bg="lightgreen")
        self.canvas.grid(row=1, column=0, columnspan=3, pady=10)
        self.canvas.bind("<Button-1>", self.on_canvas_click)

        # دکمه شروع مجدد
        self.reset_button = tk.Button(main_frame, text="شروع مجدد", command=self.reset_game, font=("Arial", 11))
        self.reset_button.grid(row=2, column=1, pady=10)

    def on_canvas_click(self, event):
        """این تابع هر کلیک روی بوم را مدیریت می‌کند."""
        
        # پیدا کردن آیتمی که روی آن کلیک شده و تگ‌های آن
        clicked_item = self.canvas.find_closest(event.x, event.y)[0]
        tags = self.canvas.gettags(clicked_item)

        # 1. بررسی اینکه آیا کلیک روی قایق بوده است (با استفاده از تگ)
        if "boat" in tags:
            if len(self.selected_passengers) > 0:
                self.move_boat()
            else:
                self.status_label.config(text="هیچ مسافری انتخاب نشده است!")
            return

        # 2. اگر کلیک روی آیتم دیگری (رودخانه، متن و...) کلیک شده بود، کاری نکن
        if not tags:
            return

        # 3. بررسی اینکه آیا کلیک روی یک فرد بوده است
        # تگ‌های افراد با 'M_' یا 'C_' شروع می‌شوند
        person_tag = None
        for tag in tags:
            if tag.startswith('M_') or tag.startswith('C_'):
                person_tag = tag
                break
        
        # اگر تگی مربوط به فرد پیدا نشد، یعنی روی چیز دیگری کلیک شده
        if person_tag is None:
            return

        item_type, item_side = person_tag.split('_')

        # بررسی اینکه آیا فرد در همان سمت قایق است
        if item_side != self.boat_side:
            self.status_label.config(text=f"این فرد در سمت {item_side} رودخانه است. قایق در سمت {self.boat_side} است.")
            return

        # اگر فرد قبلا انتخاب شده بود، انتخابش را لغو کن
        if clicked_item in self.selected_circle_ids:
            self.deselect_person(clicked_item, item_type)
        else:
            # اگر ظرفیت قایق پر نیست، فرد را انتخاب کن
            if len(self.selected_passengers) < 2:
                self.select_person(clicked_item, item_type)
            else:
                messagebox.showwarning("ظرفیت کامل", "قایق گنجایش بیش از دو نفر را ندارد!")
        
        self.update_status_message()

    def select_person(self, circle_id, person_type):
        """فردی را انتخاب کرده و ظاهرش را تغییر می‌دهد."""
        self.selected_passengers.append(person_type)
        self.selected_circle_ids.append(circle_id)
        self.update_display() # برای نمایش فرد داخل قایق

    def deselect_person(self, circle_id, person_type):
        """انتخاب یک فرد را لغو می‌کند."""
        self.selected_passengers.remove(person_type)
        self.selected_circle_ids.remove(circle_id)
        self.update_display() # برای حذف فرد از داخل قایق

    def move_boat(self):
        """قایق را به سمت مقابل حرکت می‌دهد."""
        num_m = self.selected_passengers.count('M')
        num_c = self.selected_passengers.count('C')

        # محاسبه حالت جدید
        new_left_m = self.left_m - num_m if self.boat_side == 'left' else self.left_m + num_m
        new_left_c = self.left_c - num_c if self.boat_side == 'left' else self.left_c + num_c
        new_right_m = self.right_m + num_m if self.boat_side == 'left' else self.right_m - num_m
        new_right_c = self.right_c + num_c if self.boat_side == 'left' else self.right_c - num_c

        # بررسی قانون امنیت
        if (new_left_c > new_left_m and new_left_m > 0) or (new_right_c > new_right_m and new_right_m > 0):
            messagebox.showerror("باختید!", "این حرکت مجاز نیست! میسیونرها خورده شدند.")
            # بازگرداندن انتخاب‌ها به حالت اولیه
            self.selected_passengers = []
            self.selected_circle_ids = []
            self.update_display()
            return

        # به‌روزرسانی حالت بازی
        self.left_m = new_left_m
        self.left_c = new_left_c
        self.right_m = new_right_m
        self.right_c = new_right_c
        self.boat_side = 'right' if self.boat_side == 'left' else 'left'
        self.selected_passengers = []
        self.selected_circle_ids = []

        self.update_display()
        self.check_win()

    def check_win(self):
        """بررسی می‌کند که آیا بازیکن برنده شده است یا نه."""
        if self.left_m == 0 and self.left_c == 0:
            messagebox.showinfo("بردید!", "تبریک! شما با موفقیت همه را به سمت دیگر منتقل کردید.")
            self.reset_game()

    def reset_game(self):
        """بازی را به حالت اولیه بازمی‌گرداند."""
        self.left_m = 3
        self.left_c = 3
        self.right_m = 0
        self.right_c = 0
        self.boat_side = 'left'
        self.selected_passengers = []
        self.selected_circle_ids = []
        self.update_display()

    def update_display(self):
        """تمام عناصر گرافیکی را بر اساس حالت فعلی بازی به‌روز می‌کند."""
        self.canvas.delete("all")
        
        # رسم رودخانه
        self.canvas.create_rectangle(200, 0, 500, 300, fill="lightblue", outline="darkblue")
        self.canvas.create_text(350, 20, text="رودخانه", font=("Arial", 14, "bold"))

        # رسم قایق (با اضافه کردن تگ "boat")
        boat_coords = self.get_boat_coords()
        self.canvas.create_rectangle(boat_coords[0], boat_coords[1], boat_coords[2], boat_coords[3], fill="brown", outline="black", width=3, tags="boat")
        
        # --- نمایش افراد داخل قایق ---
        boat_center_x = (boat_coords[0] + boat_coords[2]) / 2
        boat_center_y = (boat_coords[1] + boat_coords[3]) / 2
        for i, p_type in enumerate(self.selected_passengers):
            offset_x = (i - 0.5) * 25 # قرار دادن افراد کنار هم
            color = "red" if p_type == 'M' else "blue"
            self.canvas.create_oval(
                boat_center_x + offset_x - 10, boat_center_y - 10,
                boat_center_x + offset_x + 10, boat_center_y + 10,
                fill=color, outline="black"
            )

        # رسم افراد در سمت چپ
        self.draw_people(50, 100, self.left_m, 'M', 'left', 'red')
        self.draw_people(50, 200, self.left_c, 'C', 'left', 'blue')

        # رسم افراد در سمت راست
        self.draw_people(550, 100, self.right_m, 'M', 'right', 'red')
        self.draw_people(550, 200, self.right_c, 'C', 'right', 'blue')
        
        self.update_status_message()

    def draw_people(self, start_x, y, count, person_type, side, color):
        """تعداد مشخصی از افراد را در مکان مشخص رسم می‌کند."""
        for i in range(count):
            x = start_x + i * 35
            circle_id = self.canvas.create_oval(x, y, x + 30, y + 30, fill=color, outline="black", tags=f"{person_type}_{side}")
            # اگر این دایره قبلا انتخاب شده بود، حالت توخالی آن را بازیابی کن
            if circle_id in self.selected_circle_ids:
                self.canvas.itemconfig(circle_id, fill="", width=3)

    def get_boat_coords(self):
        """مختصات صحیح قایق را برمی‌گرداند."""
        if self.boat_side == 'left':
            return 100, 120, 200, 170
        else: # right
            return 500, 120, 600, 170

    def update_status_message(self):
        """پیام وضعیت را به‌روز می‌کند."""
        side_text = "چپ" if self.boat_side == 'left' else "راست"
        passenger_count = len(self.selected_passengers)
        
        if passenger_count == 0:
            message = f"قایق در سمت {side_text} است. روی افراد برای سوار شدن کلیک کنید."
        else:
            message = f"{passenger_count} مسافر انتخاب شد. روی قایق کلیک کنید تا حرکت کند."
        
        self.status_label.config(text=message)


if __name__ == "__main__":
    root = tk.Tk()
    game = MissionaryCannibalGame(root)
    root.mainloop()