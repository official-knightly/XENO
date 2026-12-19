import tkinter as tk
from tkinter import filedialog, messagebox
import pathlib, shutil, subprocess, threading, queue

class Editor:
    def __init__(self, root):
        self.root = root
        self.path = None
        self.events = queue.Queue()
        self.running = False
        root.title("XENO — Luau Studio")
        root.geometry("900x650")
        bar = tk.Frame(root)
        bar.pack(fill="x")
        for label, action in [("New", self.new), ("Open", self.open), ("Save", self.save), ("Run Luau", self.run)]:
            tk.Button(bar, text=label, command=action).pack(side="left", padx=4, pady=5)
        self.editor = tk.Text(root, bg="#171923", fg="#eeeeff", insertbackground="white", font=("Courier", 12), undo=True)
        self.editor.pack(fill="both", expand=True)
        self.output = tk.Text(root, height=8, bg="#101118", fg="#b7c9ef", font=("Courier", 10))
        self.output.pack(fill="x")
        self.editor.insert("1.0", 'print("Hello from XENO")\n')
        root.after(100, self.poll)
    def new(self):
        self.path = None
        self.editor.delete("1.0", "end")
    def open(self):
        p = filedialog.askopenfilename(filetypes=[("Luau scripts", "*.luau *.lua"), ("All files", "*.*")])
        if p:
            try:
                data = pathlib.Path(p).read_text(encoding="utf-8")
                self.editor.delete("1.0", "end")
                self.editor.insert("1.0", data)
                self.path = p
            except OSError as e: messagebox.showerror("Open", str(e))
    def save(self):
        p = self.path or filedialog.asksaveasfilename(defaultextension=".luau")
        if not p: return False
        try:
            pathlib.Path(p).write_text(self.editor.get("1.0", "end-1c"), encoding="utf-8")
            self.path = p
            return True
        except OSError as e:
            messagebox.showerror("Save", str(e))
            return False
    def run(self):
        if self.running: return
        exe = shutil.which("luau")
        if not exe:
            messagebox.showinfo("Luau runtime", "Install the official Luau CLI and add it to PATH to run standalone scripts.")
            return
        if not self.save(): return
        self.running = True
        self.output.delete("1.0", "end")
        path = self.path
        def worker():
            try:
                p = subprocess.run([exe, path], capture_output=True, text=True, timeout=30)
                self.events.put(p.stdout + p.stderr)
            except Exception as e: self.events.put(str(e))
        threading.Thread(target=worker, daemon=True).start()
    def poll(self):
        try:
            while True:
                self.output.insert("end", self.events.get_nowait())
                self.running = False
        except queue.Empty: pass
        self.root.after(100, self.poll)

if __name__ == "__main__":
    root = tk.Tk()
    Editor(root)
    root.mainloop()
