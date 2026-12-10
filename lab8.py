import tkinter as tk
from tkinter import filedialog, messagebox, ttk


RISK_SCORE = {"низкий": 1, "средний": 2, "высокий": 3}



class Investment:
    def __init__(self, number, object_type, amount, profitability, risk, term_years):
        self.number = number                
        self.object_type = object_type      
        self.amount = amount                
        self.profitability = profitability
        self.risk = risk                    
        self.term_years = term_years        

    def get_size_category(self):
        if self.amount < 1000000:
            return "Мелкий"
        elif self.amount <= 5000000:
            return "Средний"
        else:
            return "Крупный"

    def get_risk_score(self):
        return RISK_SCORE.get(self.risk, 2)

    def get_expected_income(self):
        
        return self.amount * self.profitability / 100 * self.term_years

    def get_score(self):
        
        return self.profitability / self.get_risk_score()


investments = []  

COLORS = ["#e6194b", "#3cb44b", "#4363d8", "#f58231", "#911eb4",
          "#46f0f0", "#f032e6", "#bcf60c", "#fabebe", "#008080"]


def load_investments(filename):
    loaded = []
    errors = 0
    file = open(filename, "r", encoding="utf-8")
    for line in file:
        line = line.strip()
        if line == "":
            continue
        parts = line.split(",")
        if len(parts) != 6:
            errors += 1
            continue
        number_t, object_type, amount_t, profit_t, risk, term_t = parts
        object_type = object_type.strip()
        risk = risk.strip().lower()

        if not number_t.strip().isdigit():
            errors += 1
            continue
        try:
            amount = float(amount_t.strip())
            profitability = float(profit_t.strip())
            term_years = int(term_t.strip())
        except ValueError:
            errors += 1
            continue

        if amount <= 0 or object_type == "" or profitability <= 0 or term_years <= 0:
            errors += 1
            continue
        if risk not in RISK_SCORE:
            errors += 1
            continue

        number = int(number_t.strip())
        loaded.append(Investment(number, object_type, amount, profitability, risk, term_years))
    file.close()
    if errors > 0:
        messagebox.showwarning("Внимание", "Пропущено строк с ошибками: " + str(errors))
    return loaded


def segment_by_object_type(inv_list):
    result = {}
    for inv in inv_list:
        if inv.object_type in result:
            result[inv.object_type] += 1
        else:
            result[inv.object_type] = 1
    return result


def segment_by_size(inv_list):
    result = {"Мелкий": 0, "Средний": 0, "Крупный": 0}
    for inv in inv_list:
        result[inv.get_size_category()] += 1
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

def compare_investments(inv_list, budget):
    affordable = [inv for inv in inv_list if inv.amount <= budget]
    affordable.sort(key=lambda inv: inv.get_score(), reverse=True)
    return affordable


def on_load_file():
    global investments
    filename = filedialog.askopenfilename(filetypes=[("CSV файлы", "*.csv"), ("Все файлы", "*.*")])
    if filename == "":
        return
    investments = load_investments(filename)
    label_status.config(text="Загружено вариантов: " + str(len(investments)))


def on_show_by_type():
    if len(investments) == 0:
        messagebox.showinfo("Информация", "Сначала загрузите файл")
        return
    data = segment_by_object_type(investments)
    draw_pie_chart(canvas, data, "Варианты по видам объектов")


def on_show_by_size():
    if len(investments) == 0:
        messagebox.showinfo("Информация", "Сначала загрузите файл")
        return
    data = segment_by_size(investments)
    draw_pie_chart(canvas, data, "Варианты по размеру суммы")


def on_compare():
    if len(investments) == 0:
        messagebox.showinfo("Информация", "Сначала загрузите файл")
        return
    try:
        budget = float(entry_budget.get())
        if budget <= 0:
            raise ValueError
    except ValueError:
        messagebox.showerror("Ошибка", "Введите бюджет положительным числом")
        return

    result = compare_investments(investments, budget)

    for row in tree.get_children():
        tree.delete(row)

    if len(result) == 0:
        label_recommend.config(text="Нет вариантов в пределах вашего бюджета")
        return

    for i, inv in enumerate(result):
        income = round(inv.get_expected_income())
        score = round(inv.get_score(), 2)
        tag = "best" if i == 0 else ""
        tree.insert("", "end", values=(inv.number, inv.object_type, round(inv.amount),
                                        inv.profitability, inv.risk, inv.term_years,
                                        income, score), tags=(tag,))

    best = result[0]
    label_recommend.config(
        text="Рекомендуется: договор №" + str(best.number) + " (" + best.object_type +
             "), ожидаемый доход за " + str(best.term_years) + " лет: " +
             str(round(best.get_expected_income())) + " руб."
    )


root = tk.Tk()
root.title("Куда вложить деньги — сравнение вариантов инвестиций")
root.geometry("800x600")

frame_top = tk.Frame(root)
frame_top.pack(pady=10)

btn_load = tk.Button(frame_top, text="Загрузить файл", command=on_load_file)
btn_load.grid(row=0, column=0, padx=5)

btn_type = tk.Button(frame_top, text="Диаграмма по видам объектов", command=on_show_by_type)
btn_type.grid(row=0, column=1, padx=5)

btn_size = tk.Button(frame_top, text="Диаграмма по размеру", command=on_show_by_size)
btn_size.grid(row=0, column=2, padx=5)

label_status = tk.Label(root, text="Файл не загружен")
label_status.pack()

canvas = tk.Canvas(root, width=600, height=280, bg="white")
canvas.pack(pady=10)

frame_budget = tk.Frame(root)
frame_budget.pack(pady=5)

tk.Label(frame_budget, text="У меня есть для вложения (руб.):").pack(side="left")
entry_budget = tk.Entry(frame_budget, width=12)
entry_budget.insert(0, "3000000")
entry_budget.pack(side="left", padx=5)
tk.Button(frame_budget, text="Подобрать вариант", command=on_compare).pack(side="left")

columns = ("number", "type", "amount", "profit", "risk", "term", "income", "score")
tree = ttk.Treeview(root, columns=columns, show="headings", height=8)
tree.heading("number", text="№")
tree.heading("type", text="Объект")
tree.heading("amount", text="Сумма, руб.")
tree.heading("profit", text="Доходность, %")
tree.heading("risk", text="Риск")
tree.heading("term", text="Срок, лет")
tree.heading("income", text="Ожид. доход, руб.")
tree.heading("score", text="Оценка")
for col in columns:
    tree.column(col, width=90, anchor="center")
tree.pack(padx=10, pady=10, fill="x")
tree.tag_configure("best", background="#d4f7d4")

label_recommend = tk.Label(root, text="", font=("Arial", 10, "bold"), fg="#2e7d32")
label_recommend.pack(pady=5)

root.mainloop()
