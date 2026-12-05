"""Simple animated interface for the Warnsdorff Knight's Tour solver."""

from __future__ import annotations

import queue
import threading
import time
import tkinter as tk
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageTk

from src.csp.csp import csp_backtracking
from src.csp.knight import Knight


ROOT_DIR = Path(__file__).resolve().parent
ASSETS = ROOT_DIR / "assets"
BOARD_AREA = (197 / 1297, 132 / 1213, 1100 / 1297, 1043 / 1213)
PINK = "#f7a8c9"
BERRY = "#a8326e"


class KnightTourGUI:
    def __init__(self, root: tk.Tk):
        self.root = root
        root.title("Knight's Tour")
        root.configure(bg="#f9c2dc")
        root.minsize(650, 650)

        image = Image.open(ASSETS / "board.png").convert("RGBA")
        left, top, right, bottom = BOARD_AREA
        self.board = image.crop((round(image.width * left), round(image.height * top),
                                 round(image.width * right), round(image.height * bottom)))
        self.knight = Image.open(ASSETS / "knight.png").convert("RGBA")
        font_path = ASSETS / "PressStart2P-Regular.ttf"
        self.font_path = font_path if font_path.is_file() else None

        self.path: list[tuple[int, int]] = []
        self.step = 0
        self.running = False
        self.searching = False
        self.result_summary = ""
        self.after_id = None
        self.result_queue: queue.Queue = queue.Queue()
        self.photos = []

        tk.Label(root, text="KNIGHT'S TOUR", bg=BERRY, fg="white",
                 font=("TkFixedFont", 16, "bold"), pady=12).pack(fill="x", padx=12, pady=(12, 6))
        self.status = tk.StringVar(value="Press SOLVE to find a tour with Warnsdorff's Rule")
        tk.Label(root, textvariable=self.status, bg="#f9c2dc", fg=BERRY,
                 font=("TkFixedFont", 9), pady=5).pack(fill="x")

        self.canvas = tk.Canvas(root, bg="#ffd6e8", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True, padx=12, pady=6)
        self.canvas.bind("<Configure>", lambda _event: self.draw_board())

        controls = tk.Frame(root, bg="#f9c2dc")
        controls.pack(pady=(4, 12))
        
        self.solve_button = tk.Button(controls, text="SOLVE", command=self.solve,
                                      bg=PINK, fg=BERRY, font=("TkFixedFont", 10, "bold"),
                                      padx=14, pady=8)
        self.solve_button.pack(side="left", padx=5)
        
        self.complexity_button = tk.Button(controls, text="COMPLEXITY", command=self.show_complexity,
                                           bg="#ffb3d1", fg=BERRY, font=("TkFixedFont", 9, "bold"),
                                           padx=14, pady=8)
        self.complexity_button.pack(side="left", padx=5)

        self.play_button = tk.Button(controls, text="PAUSE", command=self.toggle_pause,
                                     bg=PINK, fg=BERRY, font=("TkFixedFont", 10, "bold"),
                                     padx=14, pady=8, state="disabled")
        self.play_button.pack(side="left", padx=5)
        
        self.replay_button = tk.Button(controls, text="REPLAY", command=self.replay,
                                       bg=PINK, fg=BERRY, font=("TkFixedFont", 10, "bold"),
                                       padx=14, pady=8, state="disabled")
        self.replay_button.pack(side="left", padx=5)
        
        root.protocol("WM_DELETE_WINDOW", self.close)

    def solve(self):
        if self.searching:
            return
        self.searching = True
        self.path = []
        self.step = 0
        self.solve_button.configure(state="disabled")
        self.complexity_button.configure(state="disabled")
        self.status.set("Finding a tour…")

        def worker():
            knight = Knight()
            started = time.perf_counter()
            result = csp_backtracking(knight)
            elapsed = time.perf_counter() - started
            self.result_queue.put((result.assignment[:] if result else None,
                                   elapsed, getattr(knight, 'explored_nodes', 0)))

        threading.Thread(target=worker, daemon=True).start()
        self.root.after(100, self.check_result)

    def check_result(self):
        try:
            solution, elapsed, nodes = self.result_queue.get_nowait()
        except queue.Empty:
            self.root.after(100, self.check_result)
            return
        self.searching = False
        self.solve_button.configure(state="normal")
        self.complexity_button.configure(state="normal")
        if solution is None:
            self.status.set("No tour found")
            return
        self.path = solution
        self.step = 0
        self.running = True
        self.result_summary = f"{elapsed:.4f}s · {nodes:,} nodes"
        self.play_button.configure(state="normal", text="PAUSE")
        self.replay_button.configure(state="normal")
        self.draw_board()
        self.advance()

    # ==========================================
    # COMPLEXITY DISPLAY (INSTANT, NO LONG WAIT)
    # ==========================================
    def show_complexity(self):
        # 1. CREATE POPUP INSTANTLY
        popup = tk.Toplevel(self.root)
        popup.title("Complexity Analysis")
        popup.configure(bg="#f9c2dc")
        popup.geometry("600x340")
        popup.resizable(False, False)
        
        popup.transient(self.root)
        popup.lift()
        popup.focus_force()

        tk.Label(popup, text="Algorithm Complexity & Execution Time", bg=BERRY, fg="white",
                 font=("TkFixedFont", 12, "bold"), pady=10).pack(fill="x")

        # 2. RUN ONLY THE FAST ALGORITHM (Takes ~0.001 seconds)
        time_w = 0.0
        nodes_w = 0
        try:
            k_warn = Knight()
            start_w = time.perf_counter()
            csp_backtracking(k_warn)  # No max_nodes, uses the real function
            time_w = time.perf_counter() - start_w
            nodes_w = getattr(k_warn, 'explored_nodes', 0)
            run_ok = True
        except Exception as e:
            run_ok = False
            print("Complexity run failed:", e)

        # 3. BUILD THE INFO DISPLAY
        info = tk.Frame(popup, bg="#f9c2dc", pady=15)
        info.pack(fill="both", expand=True, padx=20)

        # --- Warnsdorff (MEASURED) ---
        tk.Label(info, text="Warnsdorff (CSP Heuristic) - BEST", bg="#f9c2dc", fg=BERRY,
                 font=("TkFixedFont", 11, "bold")).pack(anchor="w", pady=(0, 5))
        tk.Label(info, text="Theoretical Complexity:  O(N²)", bg="#f9c2dc", fg="black",
                 font=("TkFixedFont", 10)).pack(anchor="w")
                 
        if run_ok:
            tk.Label(info, text=f"Actual Execution Time:  {time_w:.5f} s", bg="#f9c2dc", fg="green",
                     font=("TkFixedFont", 10, "bold")).pack(anchor="w")
            tk.Label(info, text=f"Nodes Explored:  {nodes_w:,}", bg="#f9c2dc", fg="black",
                     font=("TkFixedFont", 10)).pack(anchor="w")
        else:
            tk.Label(info, text="Actual Execution Time:  (Error during run)", bg="#f9c2dc", fg="red",
                     font=("TkFixedFont", 10, "bold")).pack(anchor="w")

        # Separator
        tk.Frame(info, height=2, bg=BERRY).pack(fill="x", pady=15)

        # --- Naive (NOT MEASURED, JUST EXPECTED) ---
        tk.Label(info, text="Naive Backtracking", bg="#f9c2dc", fg=BERRY,
                 font=("TkFixedFont", 11, "bold")).pack(anchor="w", pady=(0, 5))
        tk.Label(info, text="Theoretical Complexity:  O(8⁶⁴)", bg="#f9c2dc", fg="black",
                 font=("TkFixedFont", 10)).pack(anchor="w")
                 
        # HERE IS THE HARDCODED EXPECTED TIME YOU ASKED FOR
        tk.Label(info, text="Expected Execution Time:  Several Hours / Days", bg="#f9c2dc", fg="red",
                 font=("TkFixedFont", 10, "bold")).pack(anchor="w")
        tk.Label(info, text="(Not calculated to prevent app freeze)", bg="#f9c2dc", fg="gray",
                 font=("TkFixedFont", 8, "italic")).pack(anchor="w")

        tk.Button(popup, text="Close", command=popup.destroy, bg=PINK, fg=BERRY,
                  font=("TkFixedFont", 9, "bold"), padx=15, pady=5).pack(pady=15)

    def draw_board(self):
        if not hasattr(self, "canvas") or not self.canvas.winfo_exists():
            return
        canvas_w = max(1, self.canvas.winfo_width())
        canvas_h = max(1, self.canvas.winfo_height())
        margin = 8
        scale = min((canvas_w - margin * 2) / self.board.width,
                    (canvas_h - margin * 2) / self.board.height)
        if scale <= 0:
            return
        width = max(1, int(self.board.width * scale))
        height = max(1, int(self.board.height * scale))
        offset_x = (canvas_w - width) // 2
        offset_y = (canvas_h - height) // 2
        image = self.board.resize((width, height), Image.Resampling.NEAREST)
        cell_w, cell_h = width / 8, height / 8

        overlay = Image.new("RGBA", image.size, (0, 0, 0, 0))
        draw = ImageDraw.Draw(overlay)
        shown = self.path[:self.step]
        for index, (row, col) in enumerate(shown):
            color = (217, 107, 160, 125) if index == self.step - 1 else (247, 168, 201, 75)
            draw.rectangle((round(col * cell_w), round(row * cell_h),
                            round((col + 1) * cell_w) - 1,
                            round((row + 1) * cell_h) - 1), fill=color)
        if len(shown) > 1:
            points = [(round((col + .5) * cell_w), round((row + .5) * cell_h))
                      for row, col in shown]
            draw.line(points, fill=(168, 50, 110, 170), width=max(2, round(cell_w * .1)))
        image = Image.alpha_composite(image, overlay)

        painter = ImageDraw.Draw(image)
        try:
            size = max(10, min(26, int(cell_h * .22)))
            font = ImageFont.truetype(str(self.font_path), size) if self.font_path else ImageFont.load_default()
        except OSError:
            font = ImageFont.load_default()
        for number, (row, col) in enumerate(shown, start=1):
            painter.text((round((col + .06) * cell_w), round((row + .06) * cell_h)),
                         str(number), font=font, fill=BERRY)

        self.canvas.delete("all")
        self.photos = []
        self.board_photo = ImageTk.PhotoImage(image, master=self.root)
        self.photos.append(self.board_photo)
        self.canvas.create_image(offset_x, offset_y, image=self.board_photo, anchor="nw")
        if shown:
            row, col = shown[-1]
            sprite = self.knight.copy()
            sprite.thumbnail((int(cell_w * .78), int(cell_h * .78)), Image.Resampling.NEAREST)
            self.knight_photo = ImageTk.PhotoImage(sprite, master=self.root)
            self.photos.append(self.knight_photo)
            self.canvas.create_image(offset_x + (col + .5) * cell_w,
                                     offset_y + (row + .5) * cell_h,
                                     image=self.knight_photo)
        if self.path:
            self.status.set(f"Move {self.step} / {len(self.path)} · {self.result_summary}")
        elif not self.searching:
            self.status.set("Press SOLVE to find a tour with Warnsdorff's Rule")

    def advance(self):
        self.after_id = None
        if not self.running:
            return
        if self.step < len(self.path):
            self.step += 1
            self.draw_board()
        if self.step < len(self.path):
            self.after_id = self.root.after(220, self.advance)
        else:
            self.running = False
            self.play_button.configure(text="PLAY")
            self.status.set(f"Tour complete · {len(self.path)} squares · {self.result_summary}")

    def toggle_pause(self):
        if not self.path:
            return
        self.running = not self.running
        self.play_button.configure(text="PAUSE" if self.running else "PLAY")
        if self.running:
            self.advance()
        elif self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def replay(self):
        if not self.path:
            return
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
            self.after_id = None
        self.step = 0
        self.running = True
        self.play_button.configure(text="PAUSE")
        self.draw_board()
        self.advance()

    def close(self):
        if self.after_id is not None:
            self.root.after_cancel(self.after_id)
        self.root.destroy()


def main():
    root = tk.Tk()
    KnightTourGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()