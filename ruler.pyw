"""Screen Ruler: an always-on-top bar you place under a row while reading drawings.

Drag to move, drag the right/bottom edge to resize, right-click for options.
Up/Down jumps by the ruler's own thickness, so set thickness = row height and
each press lands on the next row. Shift+arrows nudge 1 px. R rotates, Esc closes.
"""
import sys
import tkinter as tk

COLOURS = {"Yellow": "#ffd400", "Red": "#ff4d4d", "Blue": "#4da3ff", "Green": "#3ddc84", "Grey": "#9e9e9e"}
EDGE = 10  # max grab zone (px) at the right/bottom edge for resizing


def zone(size):
    return max(3, min(EDGE, size // 4))


class Ruler:
    def __init__(self, root):
        self.root = root
        root.title("Screen Ruler")
        root.overrideredirect(True)
        root.attributes("-topmost", True)
        self.w, self.h = 900, 24
        self.x = (root.winfo_screenwidth() - self.w) // 2
        self.y = root.winfo_screenheight() // 3
        self.colour = tk.StringVar(value=COLOURS["Yellow"])
        self.opacity = tk.DoubleVar(value=0.45)
        self.c = tk.Canvas(root, highlightthickness=0, bd=0)
        self.c.pack(fill="both", expand=True)
        self.menu = self._build_menu()

        self.c.bind("<Motion>", self._hover)
        self.c.bind("<ButtonPress-1>", self._press)
        self.c.bind("<B1-Motion>", self._drag)
        self.c.bind("<Button-3>", lambda e: self.menu.tk_popup(e.x_root, e.y_root))
        self.c.bind("<MouseWheel>", lambda e: self.resize(long=40 if e.delta > 0 else -40))
        self.c.bind("<Control-MouseWheel>", lambda e: self.resize(thick=2 if e.delta > 0 else -2))
        for key, dx, dy in (("Up", 0, -1), ("Down", 0, 1), ("Left", -1, 0), ("Right", 1, 0)):
            root.bind(f"<{key}>", lambda e, dx=dx, dy=dy: self.step(dx, dy))
            root.bind(f"<Shift-{key}>", lambda e, dx=dx, dy=dy: self.nudge(dx, dy))
        root.bind("r", lambda e: self.rotate())
        root.bind("<Escape>", lambda e: root.destroy())
        self.apply()

    def _build_menu(self):
        m = tk.Menu(self.root, tearoff=0)
        colours = tk.Menu(m, tearoff=0)
        for name, hexv in COLOURS.items():
            colours.add_radiobutton(label=name, value=hexv, variable=self.colour, command=self.apply)
        opac = tk.Menu(m, tearoff=0)
        for p in (25, 45, 65, 85):
            opac.add_radiobutton(label=f"{p}%", value=p / 100, variable=self.opacity, command=self.apply)
        m.add_cascade(label="Colour", menu=colours)
        m.add_cascade(label="Opacity", menu=opac)
        m.add_command(label="Rotate  (R)", command=self.rotate)
        m.add_separator()
        for tip in ("Up/Down: jump one row (= ruler thickness)", "Shift + arrows: move 1 px",
                    "Wheel: length    Ctrl + wheel: thickness", "Drag right/bottom edge: resize"):
            m.add_command(label=tip, state="disabled")
        m.add_separator()
        m.add_command(label="Close  (Esc)", command=self.root.destroy)
        return m

    # --- actions (also used by the self-test) ---
    def apply(self):
        self.root.attributes("-alpha", self.opacity.get())
        self.root.geometry(f"{self.w}x{self.h}+{self.x}+{self.y}")
        self.draw()

    def draw(self):
        c, w, h = self.c, self.w, self.h
        c.delete("all")
        c.configure(bg=self.colour.get())
        horizontal = w >= h
        length, thick = (w, h) if horizontal else (h, w)
        for i in range(0, length, 10):  # tick marks every 10 px, longer every 50/100
            t = min(thick // 2, 12 if i % 100 == 0 else 8 if i % 50 == 0 else 4)
            c.create_line(*((i, 0, i, t) if horizontal else (0, i, t, i)), fill="#222")
        # solid reading edge along the bottom (or right side when vertical)
        c.create_line(*((0, h - 1, w, h - 1) if horizontal else (w - 1, 0, w - 1, h)), fill="#000", width=2)

    def step(self, dx, dy):
        jump = min(self.w, self.h)
        self.x += dx * jump
        self.y += dy * jump
        self.apply()

    def nudge(self, dx, dy):
        self.x += dx
        self.y += dy
        self.apply()

    def rotate(self):
        self.w, self.h = self.h, self.w
        self.apply()

    def resize(self, long=0, thick=0):
        if self.w >= self.h:
            self.w, self.h = max(30, self.w + long), max(4, self.h + thick)
        else:
            self.h, self.w = max(30, self.h + long), max(4, self.w + thick)
        self.apply()

    # --- mouse ---
    def _edges(self, e):
        return e.x >= self.w - zone(self.w), e.y >= self.h - zone(self.h)

    def _hover(self, e):
        rw, rh = self._edges(e)
        self.c.configure(cursor="size_nw_se" if rw and rh else "sb_h_double_arrow" if rw
                         else "sb_v_double_arrow" if rh else "fleur")

    def _press(self, e):
        self.root.focus_force()  # so arrow keys reach the ruler
        self.mode = self._edges(e)
        self.start = (e.x_root, e.y_root, self.x, self.y, self.w, self.h)

    def _drag(self, e):
        sx, sy, ox, oy, ow, oh = self.start
        dx, dy = e.x_root - sx, e.y_root - sy
        rw, rh = self.mode
        if not (rw or rh):
            self.x, self.y = ox + dx, oy + dy
        if rw:
            self.w = max(4, ow + dx)
        if rh:
            self.h = max(4, oh + dy)
        self.apply()


if __name__ == "__main__":
    try:  # crisp on high-DPI screens
        import ctypes
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        pass
    root = tk.Tk()
    r = Ruler(root)
    if "--test" in sys.argv:
        root.update()
        x, y, w, h = r.x, r.y, r.w, r.h
        r.step(0, 1); assert (r.x, r.y) == (x, y + h)
        r.nudge(0, -1); assert r.y == y + h - 1
        r.rotate(); assert (r.w, r.h) == (h, w)
        r.step(1, 0); assert r.x == x + h  # vertical: thickness is now the width
        r.resize(long=40, thick=2); assert (r.w, r.h) == (h + 2, w + 40)
        root.update(); assert (root.winfo_width(), root.winfo_height()) == (r.w, r.h)
        root.destroy()
        print("ok")
    else:
        root.mainloop()
