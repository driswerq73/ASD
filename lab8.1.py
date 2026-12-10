import tkinter as tk
from tkinter import filedialog, messagebox


class Contract:
    def __init__(self, number, object_type, amount):
        self.number = number            
        self.object_type = object_type  
        self.amount = amount            

    def get_size_category(self):
        if self.amount < 1000000:
            return "Мелкий"
        elif self.amount <= 5000000:
            return "Средний"
        else:
            return "Крупный"


contracts = []  

COLORS = ["#e6194b", "#3cb44b", "#4363d8", "#f58231", "#911eb4",
          "#46f0f0", "#f032e6", "#bcf60c", "#fabebe", "#008080"]



def load_contracts(filename):
    loaded = []
    errors = 0
    file = open(filename, "r", encoding="utf-8")
    for line in file:
        line = line.strip()
        if line == "":
            continue
        parts = line.split(",")
        if len(parts) != 3:
            errors += 1
            continue
        number_text, object_type, amount_text = parts
        object_type = object_type.strip()
        if not number_text.strip().isdigit():
            errors += 1
            continue
        try:
            amount = float(amount_text.strip())
        except ValueError:
            errors += 1
            continue
        if amount <= 0 or object_type == "":
            errors += 1
            continue
        number = int(number_text.strip())
        loaded.append(Contract(number, object_type, amount))
    file.close()
    if errors > 0:
        messagebox.showwarning("Внимание", "Пропущено строк с ошибками: " + str(errors))
    return loaded



def segment_by_object_type(contract_list):
    result = {}
    for c in contract_list:
        if c.object_type in result:
            result[c.object_type] += 1
        else:
            result[c.object_type] = 1
    return result



def segment_by_size(contract_list):
    result = {"Мелкий": 0, "Средний": 0, "Крупный": 0}
    for c in contract_list:
        category = c.get_size_category()
        result[category] += 1
    return result



def draw_pie_chart(canvas, data, title):
    canvas.delete("all")
    canvas.create_text(150, 15, text=title, font=("Arial", 11, "bold"))

    total = sum(data.values())
    if total == 0:
        canvas.create_text(150, 150, text="Нет данных")
        return

    x0, y0, x1, y1 = 30, 40, 270, 280
    start_angle = 0
    color_index = 0
    legend_y = 40

    for key in data:
        value = data[key]
        angle = 360 * value / total
        color = COLORS[color_index % len(COLORS)]
        canvas.create_arc(x0, y0, x1, y1, start=start_angle, extent=angle,
                           fill=color, outline="white")
        start_angle += angle

        canvas.create_rectangle(280, legend_y, 295, legend_y + 15, fill=color)
        canvas.create_text(380, legend_y + 7, text=key + ": " + str(value), anchor="w")
        legend_y += 25
        color_index += 1




def on_load_file():
    global contracts
    filename = filedialog.askopenfilename(filetypes=[("CSV файлы", "*.csv"), ("Все файлы", "*.*")])
    if filename == "":
        return
    contracts = load_contracts(filename)
    label_status.config(text="Загружено договоров: " + str(len(contracts)))


def on_show_by_type():
    if len(contracts) == 0:
        messagebox.showinfo("Информация", "Сначала загрузите файл")
        return
    data = segment_by_object_type(contracts)
    draw_pie_chart(canvas, data, "Договоры по видам объектов")


def on_show_by_size():
    if len(contracts) == 0:
        messagebox.showinfo("Информация", "Сначала загрузите файл")
        return
    data = segment_by_size(contracts)
    draw_pie_chart(canvas, data, "Договоры по размеру")


root = tk.Tk()
root.title("Учёт договоров инвестиций")
root.geometry("650x400")

frame_buttons = tk.Frame(root)
frame_buttons.pack(pady=10)

btn_load = tk.Button(frame_buttons, text="Загрузить файл", command=on_load_file)
btn_load.grid(row=0, column=0, padx=5)

btn_type = tk.Button(frame_buttons, text="Диаграмма по видам объектов", command=on_show_by_type)
btn_type.grid(row=0, column=1, padx=5)

btn_size = tk.Button(frame_buttons, text="Диаграмма по размеру", command=on_show_by_size)
btn_size.grid(row=0, column=2, padx=5)

label_status = tk.Label(root, text="Файл не загружен")
label_status.pack()

canvas = tk.Canvas(root, width=600, height=300, bg="white")
canvas.pack(pady=10)

root.mainloop()
