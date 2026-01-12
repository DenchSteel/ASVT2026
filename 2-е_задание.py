import tkinter as tk
from tkinter import ttk, messagebox
import itertools

#     НЕОНОВАЯ ЦВЕТОВАЯ СХЕМА
BG = "#0b0f12"
PANEL = "#0f1417"
NEON = "#00ff88"
NEON_DIM = "#0fae6b"
NODE_IN = "#0b3d2c"
NODE_OUT = "#145f49"
WIRE = "#00ff88"

#  ВЕНТИЛЬ
class LogicGate:
    WIDTH = 80
    HEIGHT = 45

    def __init__(self, canvas, gate_type, x, y, gate_id):
        self.canvas = canvas
        self.type = gate_type
        self.x = x
        self.y = y
        self.id = gate_id
        self.inputs = [None, None]
        self.wires = []
        self.state = False

        self.dragging = False
        self.drag_x = 0
        self.drag_y = 0

        self.draw()

    #---------------------------------------------------------------------------------------------

    def draw(self):

        # основной прямоугольник
        self.rect = self.canvas.create_rectangle(
            self.x, self.y,
            self.x + self.WIDTH, self.y + self.HEIGHT,
            fill="#111418",
            outline=NEON_DIM, width=2,
            tags=(f"gate_{self.id}", "gate")
        )

        # текст
        self.label = self.canvas.create_text(
            self.x + self.WIDTH / 2,
            self.y + self.HEIGHT / 2,
            text=self.type,
            fill="white",
            font=("JetBrains Mono", 12, "bold"),
            tags=(f"gate_{self.id}", "gate")
        )

        # узлы входов
        self.input_nodes = []

        if self.type == "NOT":
            self.input_nodes.append(self.create_input_node(self.y + 20))

        elif self.type == "INPUT":
            pass

        elif self.type == "OUTPUT":
            self.input_nodes.append(self.create_input_node(self.y + 20))

        else:
            self.input_nodes.append(self.create_input_node(self.y + 10))
            self.input_nodes.append(self.create_input_node(self.y + 30))

        # выход
        if self.type != "OUTPUT":
            self.output_node = self.create_output_node(self.y + 20)
        else:
            self.output_node = None

        # входной переключатель INPUT
        if self.type == "INPUT":
            self.lamp = self.canvas.create_oval(
                self.x + 25, self.y + 12,
                self.x + 45, self.y + 32,
                fill="#103523",
                outline=NEON_DIM,
                width=2,
                tags=("lamp", f"gate_{self.id}")
            )
            self.lamp_text = self.canvas.create_text(
                self.x + 35,
                self.y + 22,
                text="0",
                fill="white",
                font=("JetBrains Mono", 12),
                tags=("lamp", f"gate_{self.id}")
            )
            self.canvas.tag_bind(self.lamp, "<Button-1>", self.toggle_input)
            self.canvas.tag_bind(self.lamp_text, "<Button-1>", self.toggle_input)

        # движение
        for tag in (self.rect, self.label):
            self.canvas.tag_bind(tag, "<Button-1>", self.start_drag)
            self.canvas.tag_bind(tag, "<B1-Motion>", self.drag)
            self.canvas.tag_bind(tag, "<ButtonRelease-1>", self.stop_drag)

    #-------------------------------------------------------------------------------

    def create_input_node(self, y):
        return self.canvas.create_oval(
            self.x - 5, y,
            self.x + 5, y + 10,
            fill=NODE_IN, outline=NEON_DIM, width=2,
            tags=("node_in", f"gate_{self.id}")
        )

    def create_output_node(self, y):
        return self.canvas.create_oval(
            self.x + self.WIDTH - 5, y,
            self.x + self.WIDTH + 5, y + 10,
            fill=NODE_OUT, outline=NEON_DIM, width=2,
            tags=("node_out", f"gate_{self.id}")
        )

    #-----------------------------------------------------------------------------------

    def toggle_input(self, event):
        self.state = not self.state
        if self.state:
            self.canvas.itemconfig(self.lamp, fill=NEON)
            self.canvas.itemconfig(self.lamp_text, text="1", fill="black")
        else:
            self.canvas.itemconfig(self.lamp, fill="#103523")
            self.canvas.itemconfig(self.lamp_text, text="0", fill="white")

    #--------------------------------------------------------------------------------------
    # DRAG & DROP
    def start_drag(self, event):
        self.dragging = True
        self.drag_x = event.x
        self.drag_y = event.y

    def drag(self, event):
        if not self.dragging:
            return

        dx = event.x - self.drag_x
        dy = event.y - self.drag_y

        self.canvas.move(self.rect, dx, dy)
        self.canvas.move(self.label, dx, dy)

        for node in self.input_nodes:
            self.canvas.move(node, dx, dy)

        if self.output_node:
            self.canvas.move(self.output_node, dx, dy)

        if self.type == "INPUT":
            self.canvas.move(self.lamp, dx, dy)
            self.canvas.move(self.lamp_text, dx, dy)

        # обновляем провода
        for wire in self.wires:
            wire.update()

        self.drag_x = event.x
        self.drag_y = event.y

    def stop_drag(self, event):
        self.dragging = False

    #------------------------------------------------------------------------------------------------

    def get_output(self, a=None, b=None):
        if self.type == "INPUT":
            return self.state
        if self.type == "AND":
            return a and b
        if self.type == "OR":
            return a or b
        if self.type == "NOT":
            return not a
        if self.type == "XOR":
            return a != b
        if self.type == "NAND":
            return not (a and b)
        if self.type == "NOR":
            return not (a or b)
        if self.type == "OUTPUT":
            return a
        return False

#  ПРОВОД
class Wire:
    def __init__(self, canvas, start_gate, end_gate, start_node, end_node):
        self.canvas = canvas
        self.sg = start_gate
        self.eg = end_gate
        self.sn = start_node
        self.en = end_node

        self.sg.wires.append(self)
        self.eg.wires.append(self)

        self.draw()

    def get_center(self, node):
        x1, y1, x2, y2 = self.canvas.coords(node)
        return (x1+x2)/2, (y1+y2)/2

    def draw(self):
        sx, sy = self.get_center(self.sn)
        ex, ey = self.get_center(self.en)

        self.line = self.canvas.create_line(
            sx, sy, ex, ey,
            width=3, fill=WIRE,
            smooth=True, splinesteps=40
        )

    def update(self):
        sx, sy = self.get_center(self.sn)
        ex, ey = self.get_center(self.en)
        self.canvas.coords(self.line, sx, sy, ex, ey)

# СИМУЛЯТОР
class Simulator:
    def __init__(self, root):
        self.root = root
        root.title("НЕОНОВАЯ система моделирования вентилей")
        root.configure(bg=BG)
        root.geometry("1700x950")

        self.gates = []
        self.wires = []
        self.connect_mode = False
        self.first_node = None

        self.build_ui()

    #-------------------------------------------------------------------

    def build_ui(self):

        title = tk.Label(
            self.root,
            text="НЕОНОВАЯ СИСТЕМА МОДЕЛИРОВАНИЯ ВЕНТИЛЕЙ",
            fg=NEON, bg=BG,
            font=("JetBrains Mono", 22, "bold")
        )
        title.pack(pady=10)

        main = tk.Frame(self.root, bg=BG)
        main.pack(fill=tk.BOTH, expand=True)

        # левая панель — таблица
        left = tk.Frame(main, width=350, bg="#041410")
        left.pack(side=tk.LEFT, fill=tk.Y)

        self.build_truth_table(left)

        # рабочая область
        self.canvas = tk.Canvas(main, bg="#020c0a", highlightthickness=0)
        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=10, pady=10)
        self.draw_grid()

        self.canvas.bind("<Button-1>", self.canvas_click)

        # правая панель
        right = tk.Frame(main, width=300, bg=PANEL)
        right.pack(side=tk.RIGHT, fill=tk.Y)

        self.build_gate_menu(right)
        self.build_controls(right)

    #-------------------------------------------------------------------

    def build_truth_table(self, parent):
        lbl = tk.Label(
            parent, text="Таблица истинности",
            bg="#041410", fg=NEON,
            font=("JetBrains Mono", 16, "bold")
        )
        lbl.pack(pady=10)

        style = ttk.Style()
        style.theme_use("default")
        style.configure("Treeview",
                        background="#06241a",
                        fieldbackground="#06241a",
                        foreground="white",
                        font=("JetBrains Mono", 10))
        style.map("Treeview", background=[("selected", "#0b4f3a")])

        self.table = ttk.Treeview(parent, show="headings")
        self.table.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

    #-------------------------------------------------------------------

    def build_gate_menu(self, parent):
        lbl = tk.Label(
            parent, text="Вентили",
            bg=PANEL, fg=NEON,
            font=("JetBrains Mono", 16, "bold")
        )
        lbl.pack(pady=10)

        for g in ["INPUT", "OUTPUT", "AND", "OR", "NOT", "XOR", "NAND", "NOR"]:
            tk.Button(
                parent, text=g,
                bg="#092016", fg=NEON,
                font=("JetBrains Mono", 12, "bold"),
                relief=tk.FLAT,
                command=lambda t=g: self.add_gate(t)
            ).pack(fill=tk.X, padx=20, pady=5)

    #---------------------------------------------------------------------------

    def build_controls(self, parent):
        lbl = tk.Label(
            parent,
            text="Управление",
            bg=PANEL, fg=NEON,
            font=("JetBrains Mono", 16, "bold")
        )
        lbl.pack(pady=20)

        # 1)Соединить
        tk.Button(
            parent,
            text="Соединить",
            bg="#061c14", fg=NEON,
            font=("JetBrains Mono", 12),
            relief=tk.FLAT,
            command=self.toggle_connect
        ).pack(fill=tk.X, padx=20, pady=5)

        # 2Запустить схему
        tk.Button(
            parent,
            text="Запустить",
            bg="#083a23", fg=NEON,
            font=("JetBrains Mono", 12, "bold"),
            relief=tk.FLAT,
            command=self.run_simulation
        ).pack(fill=tk.X, padx=20, pady=5)

        # 3)Анализ
        tk.Button(
            parent,
            text="Анализ схемы",
            bg="#061c14", fg=NEON,
            font=("JetBrains Mono", 12),
            relief=tk.FLAT,
            command=self.analyze
        ).pack(fill=tk.X, padx=20, pady=5)

        # 4)Очистить
        tk.Button(
            parent,
            text="Очистить",
            bg="#061c14", fg=NEON,
            font=("JetBrains Mono", 12),
            relief=tk.FLAT,
            command=self.reset
        ).pack(fill=tk.X, padx=20, pady=5)

    #---------------------------------------------------------------------------------

    def draw_grid(self):
        for i in range(0, 3000, 25):
            self.canvas.create_line(i, 0, i, 3000, fill="#031811")
            self.canvas.create_line(0, i, 3000, i, fill="#031811")

    #----------------------------------------------------------------------------------

    def add_gate(self, t):
        g = LogicGate(self.canvas, t, 500, 300, len(self.gates) + 1)
        self.gates.append(g)

    #---------------------------------------------------------------------------------

    def toggle_connect(self):
        self.connect_mode = not self.connect_mode
        self.first_node = None

    #---------------------------------------------------------------------------------

    def canvas_click(self, event):
        if not self.connect_mode:
            return

        item = self.canvas.find_closest(event.x, event.y)[0]
        tags = self.canvas.gettags(item)

        if "node_out" in tags and self.first_node is None:
            self.first_node = item
            self.canvas.itemconfig(item, outline=NEON, width=4)

        elif "node_in" in tags and self.first_node is not None:
            start = self.find_gate(self.first_node)
            end = self.find_gate(item)

            if start and end:
                wire = Wire(self.canvas, start, end, self.first_node, item)
                self.wires.append(wire)

            self.canvas.itemconfig(self.first_node, outline=NEON_DIM, width=2)
            self.first_node = None
            self.connect_mode = False

    #-----------------------------------------------------------------------------

    def find_gate(self, node):
        tags = self.canvas.gettags(node)
        for t in tags:
            if t.startswith("gate_"):
                gid = int(t.split("_")[1])
                for g in self.gates:
                    if g.id == gid:
                        return g
        return None

    # ЗАПУСК СХЕМЫ (подсветка)
    def run_simulation(self):
        outputs = [g for g in self.gates if g.type == "OUTPUT"]
        if not outputs:
            messagebox.showwarning("Ошибка", "В схеме нет OUTPUT")
            return

        # 1)вычисляем сигналы каждого вентиля
        values = {}
        for gate in self.gates:
            values[gate.id] = self.calculate_signal(gate)

        # 2)подсветка проводов
        for wire in self.wires:
            sg = wire.sg
            val = values.get(sg.id, False)
            if val:
                self.canvas.itemconfig(wire.line, fill="#00ff88", width=4)
            else:
                self.canvas.itemconfig(wire.line, fill="#055233", width=2)

        # 3)узлы
        for gate in self.gates:
            # выход
            if gate.output_node:
                v = values.get(gate.id, False)
                self.canvas.itemconfig(
                    gate.output_node,
                    fill="#00ff88" if v else "#103523"
                )

            # входы
            for node in gate.input_nodes:
                incoming = False
                for wire in self.wires:
                    if wire.en == node:
                        incoming = values.get(wire.sg.id, False)
                self.canvas.itemconfig(
                    node,
                    fill="#00ff88" if incoming else NODE_IN
                )

            # INPUT лампы
            if gate.type == "INPUT":
                v = values.get(gate.id, False)
                self.canvas.itemconfig(
                    gate.lamp,
                    fill="#00ff88" if v else "#103523"
                )
                self.canvas.itemconfig(
                    gate.lamp_text,
                    text="1" if v else "0",
                    fill="black" if v else "white"
                )

        messagebox.showinfo("Готово", "Схема выполнена.\nТеперь можно сделать анализ.")


    #  РАСЧЁТ СИГНАЛА РЕКУРСИВНО
    def calculate_signal(self, gate):

        if gate.type == "INPUT":
            return gate.state

        values = []

        # входящие провода
        for wire in gate.wires:
            if wire.eg == gate:
                values.append(self.calculate_signal(wire.sg))

        # NOT
        if gate.type == "NOT":
            return gate.get_output(values[0] if values else 0)

        # OUTPUT
        if gate.type == "OUTPUT":
            return values[0] if values else 0

        # бинарные
        a = values[0] if len(values) > 0 else 0
        b = values[1] if len(values) > 1 else 0

        return gate.get_output(a, b)


    #  ПОЛНАЯ ТАБЛИЦА ИСТИННОСТИ (A)
    def analyze(self):

        inputs = [g for g in self.gates if g.type == "INPUT"]
        outputs = [g for g in self.gates if g.type == "OUTPUT"]

        if not inputs:
            messagebox.showwarning("Ошибка", "Нет входов INPUT")
            return
        if not outputs:
            messagebox.showwarning("Ошибка", "Нет выходов OUTPUT")
            return

        N = len(inputs)

        # очистка таблицы
        self.table.delete(*self.table.get_children())

        # заголовки
        cols = [f"IN{i+1}" for i in range(N)] + [f"OUT{i+1}" for i in range(len(outputs))]
        self.table["columns"] = cols

        for c in cols:
            self.table.heading(c, text=c)

        # перебор 2^N комбинаций
        for pattern in itertools.product([0, 1], repeat=N):

            # устанавливаем входы
            for gate, val in zip(inputs, pattern):
                gate.state = bool(val)

            # пересчитать схему
            values = {}
            for g in self.gates:
                values[g.id] = self.calculate_signal(g)

            # собрать выходы
            out_vals = []
            for out_gate in outputs:
                out_vals.append(1 if values[out_gate.id] else 0)

            # добавить строку
            self.table.insert("", "end", values=list(pattern) + out_vals)

        messagebox.showinfo("Готово", "Таблица истинности построена.")

    #---------------------------------------------------------------------------------

    def reset(self):
        self.canvas.delete("all")
        self.wires.clear()
        self.gates.clear()
        self.draw_grid()


def main():
    root = tk.Tk()
    Simulator(root)
    root.mainloop()

if __name__ == "__main__":
    main()
    
#все, бетте!