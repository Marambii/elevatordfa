"""
Elevator DFA simulator (JKUAT Towers)

Formal definition
-----------------
M = (Q, Sigma, delta, q0, F)

Q     = {F1, F2, F3, F4, F5, F6}              (the floor the elevator is on)
Sigma = {A1..A6, B1..B6, C1..C6} U {n}        (door + requested floor, or "n" = no input)
q0    = F1
F     = Q

Door rules
----------
Going UP    : door A serves floors 1-2, door B floors 3-4, door C floors 5-6.
Going DOWN  : any door (A, B or C) can go to any lower floor.
Wrong door on an up request, requesting the current floor, or "n"
-> the elevator stays where it is (so delta is a total function: a DFA).

Run:  python elevator_dfa.py
"""

import tkinter as tk
from tkinter import ttk

# --------------------------------------------------------------------------
# 1. The DFA itself (no GUI code in here)
# --------------------------------------------------------------------------
FLOORS = [1, 2, 3, 4, 5, 6]
DOORS = ["A", "B", "C"]
UP_DOOR = {1: "A", 2: "A", 3: "B", 4: "B", 5: "C", 6: "C"}

Q = [f"F{i}" for i in FLOORS]
SIGMA = [d + str(f) for d in DOORS for f in FLOORS] + ["n"]
Q0 = "F1"
F = set(Q)


def delta(state: str, symbol: str) -> str:
    """Transition function delta : Q x Sigma -> Q."""
    current = int(state[1:])
    if symbol == "n":
        return state
    door, target = symbol[0], int(symbol[1:])
    if target < current:                       # going down: any door works
        return f"F{target}"
    if target > current and UP_DOOR[target] == door:   # going up: correct door only
        return f"F{target}"
    return state                               # same floor or wrong door: stay


def explain(state: str, symbol: str) -> str:
    """Human-readable reason for what delta did (used by the UI log)."""
    current = int(state[1:])
    if symbol == "n":
        return "No input - waiting"
    door, target = symbol[0], int(symbol[1:])
    if target == current:
        return "Already on that floor"
    if target < current:
        return "Moving down (any door)"
    if UP_DOOR[target] == door:
        return "Moving up (correct door)"
    return f"Ignored: going up to floor {target} needs door {UP_DOOR[target]}"


def accepts(word):
    """Run the DFA on a list of symbols from q0; True if it ends in a final state."""
    state = Q0
    for s in word:
        state = delta(state, s)
    return state in F


# --------------------------------------------------------------------------
# 2. The user interface
# --------------------------------------------------------------------------
DOOR_COLOR = {"A": "#1D9E75", "B": "#7F77DD", "C": "#D85A30"}
ROW_H = 76          # pixel height of one floor
TOP = 12            # top margin of the shaft
SHAFT_X0, SHAFT_X1 = 90, 200


class ElevatorApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Elevator DFA Simulator - JKUAT Towers")
        root.configure(padx=12, pady=12)

        self.state = Q0
        self.moving = False
        self.step_no = 0
        self.door_var = tk.StringVar(value="A")
        self.buttons = []

        self._build_canvas()
        self._build_controls()
        self._draw_car(self._row_y(1))
        self._update_labels("Elevator ready on floor 1.")

    # ---------- layout ----------
    def _build_canvas(self):
        h = TOP * 2 + ROW_H * len(FLOORS)
        self.canvas = tk.Canvas(self.root, width=290, height=h,
                                bg="white", highlightthickness=1,
                                highlightbackground="#bbb")
        self.canvas.grid(row=0, column=0, rowspan=2, padx=(0, 14), sticky="n")

        self.canvas.create_rectangle(SHAFT_X0, TOP, SHAFT_X1, TOP + ROW_H * 6,
                                     fill="#f1efe8", outline="#444")
        for f in FLOORS:
            y = self._row_y(f)
            self.canvas.create_line(SHAFT_X0 - 40, y + ROW_H, SHAFT_X1 + 70,
                                    y + ROW_H, fill="#999")
            self.canvas.create_text(8, y + ROW_H // 2, text=f"Floor {f}",
                                    anchor="w", font=("Arial", 11, "bold"))
            d = UP_DOOR[f]
            self.canvas.create_text(SHAFT_X1 + 12, y + ROW_H // 2,
                                    text=f"up via\ndoor {d}", anchor="w",
                                    fill=DOOR_COLOR[d], font=("Arial", 10, "bold"))
        self.car = None
        self.car_text = None

    def _build_controls(self):
        right = ttk.Frame(self.root)
        right.grid(row=0, column=1, sticky="nw")

        self.state_lbl = ttk.Label(right, font=("Arial", 16, "bold"))
        self.state_lbl.grid(row=0, column=0, columnspan=6, sticky="w")
        self.msg_lbl = ttk.Label(right, wraplength=380, foreground="#333")
        self.msg_lbl.grid(row=1, column=0, columnspan=6, sticky="w", pady=(2, 10))

        ttk.Label(right, text="1. Choose a door:").grid(
            row=2, column=0, columnspan=6, sticky="w")
        for i, d in enumerate(DOORS):
            tk.Radiobutton(right, text=f"Door {d}", variable=self.door_var,
                           value=d, indicatoron=0, width=9, pady=4,
                           selectcolor=DOOR_COLOR[d], fg="black",
                           font=("Arial", 10, "bold")
                           ).grid(row=3, column=i * 2, columnspan=2, pady=4)

        ttk.Label(right, text="2. Press a floor button:").grid(
            row=4, column=0, columnspan=6, sticky="w", pady=(8, 0))
        for i, f in enumerate(FLOORS):
            b = tk.Button(right, text=str(f), width=4, height=2,
                          font=("Arial", 12, "bold"),
                          command=lambda f=f: self.press(self.door_var.get() + str(f)))
            b.grid(row=5, column=i, padx=2, pady=4)
            self.buttons.append(b)

        nb = tk.Button(right, text="No input (n)", command=lambda: self.press("n"))
        nb.grid(row=6, column=0, columnspan=3, sticky="ew", pady=4, padx=2)
        rb = tk.Button(right, text="Reset to F1", command=self.reset)
        rb.grid(row=6, column=3, columnspan=3, sticky="ew", pady=4, padx=2)
        db = tk.Button(right, text="Run demo sequence", command=self.run_demo)
        db.grid(row=7, column=0, columnspan=3, sticky="ew", padx=2)
        tb = tk.Button(right, text="Show transition table", command=self.show_table)
        tb.grid(row=7, column=3, columnspan=3, sticky="ew", padx=2)
        self.buttons += [nb, rb, db, tb]

        ttk.Label(right, text="Transition log:").grid(
            row=8, column=0, columnspan=6, sticky="w", pady=(12, 2))
        cols = ("step", "from", "input", "to", "note")
        self.log = ttk.Treeview(right, columns=cols, show="headings", height=11)
        for c, w in zip(cols, (40, 50, 55, 50, 220)):
            self.log.heading(c, text=c.capitalize())
            self.log.column(c, width=w, anchor="w")
        self.log.grid(row=9, column=0, columnspan=6, sticky="nsew")
        self.log.tag_configure("ignored", foreground="#a32d2d")
        self.log.tag_configure("moved", foreground="#0f6e56")

    # ---------- drawing ----------
    def _row_y(self, floor):
        return TOP + (6 - floor) * ROW_H

    def _draw_car(self, y, color="#378ADD"):
        if self.car:
            self.canvas.delete(self.car)
            self.canvas.delete(self.car_text)
        self.car = self.canvas.create_rectangle(
            SHAFT_X0 + 8, y + 6, SHAFT_X1 - 8, y + ROW_H - 6,
            fill=color, outline="#0c447c", width=2)
        self.car_text = self.canvas.create_text(
            (SHAFT_X0 + SHAFT_X1) // 2, y + ROW_H // 2, text=self.state,
            fill="white", font=("Arial", 14, "bold"))
        self.car_y = y

    def _update_labels(self, msg):
        self.state_lbl.config(text=f"Current state: {self.state}   (final state)")
        self.msg_lbl.config(text=msg)

    def _set_buttons(self, enabled):
        for b in self.buttons:
            b.config(state="normal" if enabled else "disabled")

    # ---------- behaviour ----------
    def press(self, symbol, on_done=None):
        if self.moving:
            return
        old = self.state
        new = delta(old, symbol)
        note = explain(old, symbol)
        self.step_no += 1
        tag = "moved" if new != old else ("ignored" if "Ignored" in note else "")
        self.log.insert("", "end", values=(self.step_no, old, symbol, new, note),
                        tags=(tag,))
        self.log.yview_moveto(1)
        self.state = new

        if new == old:
            self._draw_car(self.car_y)
            self._update_labels(f"{old} --{symbol}--> {new}.  {note}")
            if on_done:
                self.root.after(500, on_done)
            return

        self.moving = True
        self._set_buttons(False)
        target_y = self._row_y(int(new[1:]))
        door = symbol[0]
        self._update_labels(f"{old} --{symbol}--> {new}.  {note}")
        self._animate(target_y, DOOR_COLOR[door], on_done)

    def _animate(self, target_y, color, on_done):
        step = 5
        if abs(self.car_y - target_y) <= step:
            self._draw_car(target_y, color)
            self.moving = False
            self._set_buttons(True)
            self._update_labels(f"Arrived at {self.state}. Doors open, waiting for input.")
            if on_done:
                self.root.after(500, on_done)
            return
        y = self.car_y + (step if target_y > self.car_y else -step)
        self.canvas.delete(self.car)
        self.canvas.delete(self.car_text)
        self.car = self.canvas.create_rectangle(
            SHAFT_X0 + 8, y + 6, SHAFT_X1 - 8, y + ROW_H - 6,
            fill=color, outline="#0c447c", width=2)
        self.car_text = self.canvas.create_text(
            (SHAFT_X0 + SHAFT_X1) // 2, y + ROW_H // 2, text="...",
            fill="white", font=("Arial", 14, "bold"))
        self.car_y = y
        self.root.after(15, lambda: self._animate(target_y, color, on_done))

    def reset(self):
        if self.moving:
            return
        self.state = Q0
        self.step_no = 0
        self.log.delete(*self.log.get_children())
        self._draw_car(self._row_y(1))
        self._update_labels("Reset. Elevator is on floor 1.")

    def run_demo(self):
        """F1 -B3-> F3 -A5(wrong door)-> F3 -C6-> F6 -B1-> F1 -n-> F1"""
        if self.moving:
            return
        self.reset()
        seq = ["B3", "A5", "C6", "B1", "n"]

        def next_step():
            if seq:
                self.press(seq.pop(0), on_done=next_step)
        self.root.after(300, next_step)

    def show_table(self):
        win = tk.Toplevel(self.root)
        win.title("Transition table")
        header = ["State"] + [f"{d}{f}" for f in FLOORS for d in DOORS] + ["n"]
        tree = ttk.Treeview(win, columns=header, show="headings", height=6)
        for h in header:
            tree.heading(h, text=h)
            tree.column(h, width=44 if h != "State" else 55, anchor="center")
        for s in Q:
            tree.insert("", "end", values=[s] + [
                delta(s, h) for h in header[1:]])
        tree.pack(padx=8, pady=8)


if __name__ == "__main__":
    root = tk.Tk()
    ElevatorApp(root)
    root.mainloop()