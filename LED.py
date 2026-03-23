import tkinter as tk
from tkinter import filedialog, messagebox, simpledialog
import json

ROWS = 8
COLS = 12

frames = []
current_frame = 0
cursor_r, cursor_c = 0, 0
playing = False

def new_frame():
    return [[0 for _ in range(COLS)] for _ in range(ROWS)]

def update_grid():
    for r in range(ROWS):
        for c in range(COLS):
            val = frames[current_frame][r][c]
            color = "yellow" if val else "black"
            if r == cursor_r and c == cursor_c:
                color = "red"
            buttons[r][c].config(bg=color)

def toggle_cell(r, c):
    frames[current_frame][r][c] ^= 1
    update_grid()

# --- WASD ---
def key_control(event):
    global cursor_r, cursor_c
    if event.keysym.lower() == "w":
        cursor_r = (cursor_r - 1) % ROWS
    elif event.keysym.lower() == "s":
        cursor_r = (cursor_r + 1) % ROWS
    elif event.keysym.lower() == "a":
        cursor_c = (cursor_c - 1) % COLS
    elif event.keysym.lower() == "d":
        cursor_c = (cursor_c + 1) % COLS
    elif event.keysym == "space":
        toggle_cell(cursor_r, cursor_c)
    update_grid()

# --- FRAMES ---
def add_frame():
    global current_frame
    frames.append(new_frame())
    current_frame = len(frames) - 1
    refresh()

def next_frame():
    global current_frame
    current_frame = (current_frame + 1) % len(frames)
    refresh()

def prev_frame():
    global current_frame
    current_frame = (current_frame - 1) % len(frames)
    refresh()

def refresh():
    update_grid()
    frame_label.config(text=f"Frame {current_frame+1}/{len(frames)}")

# --- PREVIEW ---
def play_animation():
    global playing
    playing = not playing
    if playing:
        animate()

def animate():
    global current_frame
    if not playing:
        return
    current_frame = (current_frame + 1) % len(frames)
    refresh()
    root.after(int(delay_entry.get()), animate)

# --- TEXT ---
FONT = {
    "A": ["0110","1001","1111","1001","1001"],
    "B": ["1110","1001","1110","1001","1110"],
    "C": ["0111","1000","1000","1000","0111"]
}

def text_to_led():
    text = simpledialog.askstring("Text", "Enter text:").upper()
    if not text:
        return

    frame = new_frame()
    col = 0

    for ch in text:
        if ch not in FONT:
            continue
        pattern = FONT[ch]
        for r in range(len(pattern)):
            for c in range(len(pattern[r])):
                if col + c < COLS and r < ROWS:
                    frame[r][col+c] = int(pattern[r][c])
        col += len(pattern[0]) + 1

    frames.append(frame)
    refresh()

# --- CODE ---
def generate_code():
    delay = int(delay_entry.get() or 500)

    code = '#include "Arduino_LED_Matrix.h"\n\n'
    code += "ArduinoLEDMatrix matrix;\n\n"
    code += "const uint8_t frames[][8][12] = {\n"

    for f in frames:
        code += "  {\n"
        for row in f:
            code += "    {" + ",".join(map(str, row)) + "},\n"
        code += "  },\n"

    code += "};\n\n"
    code += f"int totalFrames = {len(frames)};\n\n"

    code += f"""void setup() {{
  matrix.begin();
}}

void loop() {{
  for (int i = 0; i < totalFrames; i++) {{
    matrix.renderBitmap(frames[i], 8, 12);
    delay({delay});
  }}
}}
"""

    top = tk.Toplevel(root)
    text = tk.Text(top)
    text.insert("1.0", code)
    text.pack(expand=True, fill="both")

# --- UI ---
root = tk.Tk()
root.title("LED Matrix PRO")

root.bind("<Key>", key_control)

frames.append(new_frame())

grid_frame = tk.Frame(root)
grid_frame.pack()

buttons = []
for r in range(ROWS):
    row = []
    for c in range(COLS):
        btn = tk.Button(grid_frame, bg="black", width=2, height=1,
                        command=lambda r=r, c=c: toggle_cell(r, c))
        btn.grid(row=r, column=c)
        row.append(btn)
    buttons.append(row)

controls = tk.Frame(root)
controls.pack()

tk.Button(controls, text="◀", command=prev_frame).grid(row=0, column=0)
tk.Button(controls, text="▶", command=next_frame).grid(row=0, column=1)
tk.Button(controls, text="➕ Frame", command=add_frame).grid(row=0, column=2)
tk.Button(controls, text="▶️ Play", command=play_animation).grid(row=0, column=3)
tk.Button(controls, text="🔤 Text", command=text_to_led).grid(row=0, column=4)
tk.Button(controls, text="Generate Code", command=generate_code).grid(row=0, column=5)

frame_label = tk.Label(root)
frame_label.pack()

delay_entry = tk.Entry(root)
delay_entry.insert(0, "300")
delay_entry.pack()

refresh()
root.mainloop()