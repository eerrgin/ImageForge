"""ImageForge desktop gallery — original UI by Ergin Kaplan (2026). Tkinter + Pillow."""
from __future__ import annotations

import threading
from pathlib import Path
from tkinter import (
    BOTH, BOTTOM, END, LEFT, RIGHT, TOP, X, Y, BooleanVar, Canvas, Frame, Label,
    Scrollbar, StringVar, Text, Tk, Toplevel, filedialog, messagebox, ttk,
)
from PIL import Image, ImageTk
from app.image_engine import (
    audit_batch, clean_image, find_visual_duplicates, format_bytes, inspect_image,
    is_supported, list_images_in_folder, load_display_image, make_thumbnail,
)

BG, PANEL, ACCENT, TEXT, MUTED, DANGER = (
    "#0f1419", "#171d25", "#3dd6c6", "#e8eef5", "#8a9bb0", "#ff6b7a",
)


class ImageForgeDesktop:
    def __init__(self) -> None:
        self.root = Tk()
        self.root.title("ImageForge — Ergin Kaplan")
        self.root.geometry("1180x720")
        self.root.minsize(900, 560)
        self.root.configure(bg=BG)
        self.lang = StringVar(value="tr")
        self.paths: list[Path] = []
        self.index = 0
        self.zoom = 1.0
        self.fit_mode = True
        self.pan_x = self.pan_y = 0
        self._drag = None
        self._photo = None
        self._thumbs: list = []
        self._slide_job = None
        self.slideshow_on = BooleanVar(value=False)
        self.status = StringVar(value="")
        self.info = StringVar(value="")
        self.export_dir = Path.home() / "ImageForge-Export"
        self._style()
        self._ui()
        self._keys()
        self._lang("tr")
        self._empty()

    def _style(self) -> None:
        s = ttk.Style(self.root)
        try:
            s.theme_use("clam")
        except Exception:
            pass
        s.configure("TFrame", background=BG)
        s.configure("Accent.TButton", background=ACCENT, foreground="#04201c", padding=(10, 6))
        s.map("Accent.TButton", background=[("active", "#2bbdad")])
        s.configure("Ghost.TButton", background=PANEL, foreground=TEXT, padding=(10, 6))
        s.map("Ghost.TButton", background=[("active", "#222b36")])

    def _lang(self, code: str) -> None:
        self.lang.set(code)
        tr = code == "tr"
        self.lbl_title.configure(text="ImageForge  \u00b7  Yerel Galeri" if tr else "ImageForge  \u00b7  Local Gallery")
        self.btn_open.configure(text="Dosya ac" if tr else "Open files")
        self.btn_folder.configure(text="Klasor" if tr else "Folder")
        self.btn_fit.configure(text="Sigdir" if tr else "Fit")
        self.btn_slide.configure(text="Slayt" if tr else "Slide")
        self.btn_audit.configure(text="Gizlilik" if tr else "Privacy")
        self.btn_dup.configure(text="Benzerler" if tr else "Duplicates")
        self.btn_clean.configure(text="Temizle & disa aktar" if tr else "Clean & export")
        self.btn_lang.configure(text="EN" if tr else "TR")
        self.lbl_license.configure(
            text="(c) 2026 Ergin Kaplan  \u00b7  MIT  \u00b7  Ozgun eser"
            if tr else "(c) 2026 Ergin Kaplan  \u00b7  MIT  \u00b7  Original work"
        )
        if not self.paths:
            self.status.set(
                "Dosya/klasor ac \u00b7 Ok \u00b7 +/- zoom \u00b7 F sigdir \u00b7 Space slayt"
                if tr else "Open files/folder \u00b7 Arrows \u00b7 +/- zoom \u00b7 F fit \u00b7 Space slide"
            )

    def toggle_lang(self) -> None:
        self._lang("en" if self.lang.get() == "tr" else "tr")
        if self.paths:
            self._refresh_info()

    def _ui(self) -> None:
        top = Frame(self.root, bg=BG, padx=12, pady=10)
        top.pack(side=TOP, fill=X)
        self.lbl_title = Label(top, text="", bg=BG, fg=TEXT, font=("Segoe UI", 14, "bold"))
        self.lbl_title.pack(side=LEFT)
        right = Frame(top, bg=BG)
        right.pack(side=RIGHT)
        self.btn_lang = ttk.Button(right, text="EN", style="Ghost.TButton", command=self.toggle_lang)
        self.btn_lang.pack(side=RIGHT, padx=3)
        self.btn_clean = ttk.Button(right, text="", style="Accent.TButton", command=self.run_clean)
        self.btn_clean.pack(side=RIGHT, padx=3)
        self.btn_dup = ttk.Button(right, text="", style="Ghost.TButton", command=self.run_duplicates)
        self.btn_dup.pack(side=RIGHT, padx=3)
        self.btn_audit = ttk.Button(right, text="", style="Ghost.TButton", command=self.run_audit)
        self.btn_audit.pack(side=RIGHT, padx=3)

        bar = Frame(self.root, bg=PANEL, padx=10, pady=8)
        bar.pack(side=TOP, fill=X)
        self.btn_open = ttk.Button(bar, text="", style="Ghost.TButton", command=self.open_files)
        self.btn_open.pack(side=LEFT, padx=2)
        self.btn_folder = ttk.Button(bar, text="", style="Ghost.TButton", command=self.open_folder)
        self.btn_folder.pack(side=LEFT, padx=2)
        ttk.Button(bar, text="<", style="Ghost.TButton", command=self.prev_image).pack(side=LEFT, padx=2)
        ttk.Button(bar, text=">", style="Ghost.TButton", command=self.next_image).pack(side=LEFT, padx=2)
        ttk.Button(bar, text="-", style="Ghost.TButton", command=lambda: self.nudge_zoom(0.85)).pack(side=LEFT, padx=2)
        ttk.Button(bar, text="+", style="Ghost.TButton", command=lambda: self.nudge_zoom(1.15)).pack(side=LEFT, padx=2)
        self.btn_fit = ttk.Button(bar, text="", style="Ghost.TButton", command=self.fit_to_view)
        self.btn_fit.pack(side=LEFT, padx=2)
        self.btn_slide = ttk.Button(bar, text="", style="Ghost.TButton", command=self.toggle_slideshow)
        self.btn_slide.pack(side=LEFT, padx=2)

        body = Frame(self.root, bg=BG)
        body.pack(side=TOP, fill=BOTH, expand=True, padx=10, pady=8)

        strip = Frame(body, bg=PANEL, width=168)
        strip.pack(side=LEFT, fill=Y, padx=(0, 8))
        strip.pack_propagate(False)
        self.strip_canvas = Canvas(strip, bg=PANEL, highlightthickness=0, width=150)
        sc = Scrollbar(strip, orient="vertical", command=self.strip_canvas.yview)
        self.strip_inner = Frame(self.strip_canvas, bg=PANEL)
        self.strip_inner.bind("<Configure>", lambda e: self.strip_canvas.configure(scrollregion=self.strip_canvas.bbox("all")))
        self.strip_canvas.create_window((0, 0), window=self.strip_inner, anchor="nw")
        self.strip_canvas.configure(yscrollcommand=sc.set)
        self.strip_canvas.pack(side=LEFT, fill=BOTH, expand=True)
        sc.pack(side=RIGHT, fill=Y)

        stage_wrap = Frame(body, bg=BG)
        stage_wrap.pack(side=LEFT, fill=BOTH, expand=True)
        self.stage = Canvas(stage_wrap, bg="#0a0e13", highlightthickness=0, cursor="fleur")
        self.stage.pack(fill=BOTH, expand=True)
        self.stage.bind("<Configure>", lambda _e: self._draw())
        self.stage.bind("<MouseWheel>", self._wheel)
        self.stage.bind("<Button-4>", lambda e: self.nudge_zoom(1.1))
        self.stage.bind("<Button-5>", lambda e: self.nudge_zoom(0.9))
        self.stage.bind("<ButtonPress-1>", self._pan_start)
        self.stage.bind("<B1-Motion>", self._pan_move)
        self.stage.bind("<Double-Button-1>", lambda _e: self.fit_to_view())

        info = Frame(body, bg=PANEL, width=240)
        info.pack(side=RIGHT, fill=Y, padx=(8, 0))
        info.pack_propagate(False)
        Label(info, text="INFO", bg=PANEL, fg=ACCENT, font=("Segoe UI", 9, "bold"), anchor="w").pack(fill=X, padx=12, pady=(12, 4))
        Label(info, textvariable=self.info, bg=PANEL, fg=TEXT, font=("Segoe UI", 9), justify=LEFT, anchor="nw", wraplength=210).pack(fill=BOTH, expand=True, padx=12, pady=6)

        bot = Frame(self.root, bg=BG, padx=12, pady=6)
        bot.pack(side=BOTTOM, fill=X)
        Label(bot, textvariable=self.status, bg=BG, fg=MUTED, font=("Segoe UI", 9), anchor="w").pack(side=LEFT, fill=X, expand=True)
        self.lbl_license = Label(bot, text="", bg=BG, fg="#3a5566", font=("Segoe UI", 8))
        self.lbl_license.pack(side=RIGHT)

    def _keys(self) -> None:
        r = self.root
        r.bind("<Left>", lambda _e: self.prev_image())
        r.bind("<Right>", lambda _e: self.next_image())
        r.bind("<plus>", lambda _e: self.nudge_zoom(1.15))
        r.bind("<equal>", lambda _e: self.nudge_zoom(1.15))
        r.bind("<minus>", lambda _e: self.nudge_zoom(0.85))
        r.bind("<Key-f>", lambda _e: self.fit_to_view())
        r.bind("<Key-F>", lambda _e: self.fit_to_view())
        r.bind("<space>", lambda _e: self.toggle_slideshow())
        r.bind("<Escape>", lambda _e: self.stop_slideshow())
        r.bind("<Control-o>", lambda _e: self.open_files())

    def open_files(self) -> None:
        files = filedialog.askopenfilenames(
            title="ImageForge",
            filetypes=[("Images", "*.jpg *.jpeg *.png *.webp *.bmp *.tif *.tiff *.gif"), ("All", "*.*")],
        )
        if files:
            self._load([Path(p) for p in files if is_supported(p)])

    def open_folder(self) -> None:
        folder = filedialog.askdirectory(title="ImageForge folder")
        if folder:
            self._load(list_images_in_folder(folder))

    def _load(self, paths: list[Path]) -> None:
        self.stop_slideshow()
        seen, unique = set(), []
        for p in paths:
            k = str(p.resolve())
            if k not in seen and is_supported(p):
                seen.add(k)
                unique.append(p)
        self.paths, self.index = unique, 0
        self.zoom, self.fit_mode = 1.0, True
        self.pan_x = self.pan_y = 0
        self._strip()
        if self.paths:
            self._draw()
            self._refresh_info()
            self.status.set(f"{len(self.paths)} images")
        else:
            self._empty()
            self.status.set("No images")

    def _empty(self) -> None:
        self.stage.delete("all")
        msg = "ImageForge\n\nOpen files or a folder\n\nArrows \u00b7 zoom \u00b7 slide \u00b7 privacy"
        self.stage.create_text(self.stage.winfo_width() // 2 or 400, self.stage.winfo_height() // 2 or 250, text=msg, fill=MUTED, font=("Segoe UI", 12), justify="center")
        self.info.set("")

    def _strip(self) -> None:
        for c in self.strip_inner.winfo_children():
            c.destroy()
        self._thumbs.clear()
        for i, path in enumerate(self.paths):
            try:
                photo = ImageTk.PhotoImage(make_thumbnail(path, 120))
                self._thumbs.append(photo)
                btn = Label(self.strip_inner, image=photo, bg=PANEL, cursor="hand2")
                btn.pack(pady=4, padx=6)
                btn.bind("<Button-1>", lambda _e, idx=i: self.goto(idx))
            except Exception:
                lbl = Label(self.strip_inner, text=path.name[:18], bg=PANEL, fg=MUTED, font=("Segoe UI", 8), cursor="hand2")
                lbl.pack(pady=4, padx=4)
                lbl.bind("<Button-1>", lambda _e, idx=i: self.goto(idx))

    def goto(self, idx: int) -> None:
        if not self.paths:
            return
        self.index = max(0, min(idx, len(self.paths) - 1))
        self.fit_mode, self.zoom = True, 1.0
        self.pan_x = self.pan_y = 0
        self._draw()
        self._refresh_info()

    def prev_image(self) -> None:
        if self.paths:
            self.goto((self.index - 1) % len(self.paths))

    def next_image(self) -> None:
        if self.paths:
            self.goto((self.index + 1) % len(self.paths))

    def fit_to_view(self) -> None:
        self.fit_mode, self.zoom = True, 1.0
        self.pan_x = self.pan_y = 0
        self._draw()

    def nudge_zoom(self, factor: float) -> None:
        if not self.paths:
            return
        self.fit_mode = False
        self.zoom = max(0.05, min(12.0, self.zoom * factor))
        self._draw()

    def _wheel(self, event) -> None:
        self.nudge_zoom(1.1 if event.delta > 0 else 0.9)

    def _pan_start(self, event) -> None:
        self._drag = (event.x, event.y, self.pan_x, self.pan_y)

    def _pan_move(self, event) -> None:
        if not self._drag or self.fit_mode:
            return
        ox, oy, px, py = self._drag
        self.pan_x, self.pan_y = px + (event.x - ox), py + (event.y - oy)
        self._draw()

    def _draw(self) -> None:
        self.stage.delete("all")
        if not self.paths:
            self._empty()
            return
        path = self.paths[self.index]
        try:
            cw, ch = max(self.stage.winfo_width(), 100), max(self.stage.winfo_height(), 100)
            img = load_display_image(path, max_edge=max(cw, ch) * 3)
            if self.fit_mode:
                self.zoom = min(cw / img.width, ch / img.height, 1.0)
            tw, th = max(1, int(img.width * self.zoom)), max(1, int(img.height * self.zoom))
            shown = img.resize((tw, th), Image.Resampling.LANCZOS)
            self._photo = ImageTk.PhotoImage(shown)
            self.stage.create_image(cw // 2 + self.pan_x, ch // 2 + self.pan_y, image=self._photo, anchor="center")
            self.stage.create_text(12, 12, text=f"{self.index + 1}/{len(self.paths)}  \u00b7  {path.name}", fill=MUTED, anchor="nw", font=("Segoe UI", 9))
        except Exception as err:
            self.stage.create_text(self.stage.winfo_width() // 2, self.stage.winfo_height() // 2, text=f"Failed\n{err}", fill=DANGER, font=("Segoe UI", 11), justify="center")

    def _refresh_info(self) -> None:
        if not self.paths:
            self.info.set("")
            return
        path = self.paths[self.index]
        try:
            data = inspect_image(path)
            lines = [path.name, f"{data['width']} x {data['height']}  \u00b7  {data['format']}", format_bytes(data["bytes"]), ""]
            if data["gps"]:
                lines.append("GPS present")
            meta = data.get("metadata") or {}
            if meta:
                lines.append("-- EXIF --")
                lines.extend(f"{k}: {v}" for k, v in meta.items())
            else:
                lines.append("No EXIF")
            self.info.set("\n".join(lines))
        except Exception as err:
            self.info.set(str(err))

    def toggle_slideshow(self) -> None:
        if self.slideshow_on.get():
            self.stop_slideshow()
        elif self.paths:
            self.slideshow_on.set(True)
            self.status.set("Slideshow \u00b7 Esc")
            self._tick()

    def stop_slideshow(self) -> None:
        self.slideshow_on.set(False)
        if self._slide_job is not None:
            self.root.after_cancel(self._slide_job)
            self._slide_job = None

    def _tick(self) -> None:
        if not self.slideshow_on.get() or not self.paths:
            return
        self.next_image()
        self._slide_job = self.root.after(2800, self._tick)

    def _worker(self, fn, title: str) -> None:
        if not self.paths:
            messagebox.showinfo("ImageForge", "Select images first")
            return
        self.status.set("Working...")

        def task():
            try:
                text = fn()
                self.root.after(0, lambda: self._done(title + "\n\n" + text))
            except Exception as err:
                self.root.after(0, lambda: messagebox.showerror("ImageForge", str(err)))

        threading.Thread(target=task, daemon=True).start()

    def _done(self, text: str) -> None:
        self.status.set("Done")
        win = Toplevel(self.root)
        win.title("ImageForge")
        win.geometry("560x420")
        win.configure(bg=PANEL)
        box = Text(win, bg=PANEL, fg=TEXT, font=("Consolas", 10), wrap="word", relief="flat", padx=12, pady=12)
        box.pack(fill=BOTH, expand=True)
        box.insert(END, text)
        box.configure(state="disabled")

    def run_audit(self) -> None:
        def action():
            report = audit_batch(self.paths, self.export_dir / "privacy-audit.json")
            lines = [f"{len(report['images'])} images", f"GPS: {len(report['gps_files'])}"]
            for item in report["images"]:
                if "error" in item:
                    lines.append(f"* {item['file']}: {item['error']}")
                else:
                    flags = ", ".join(item["metadata"].keys()) or "-"
                    gps = " [GPS]" if item.get("gps") else ""
                    lines.append(f"* {item['file']} {item['width']}x{item['height']}{gps} - {flags}")
            lines.append(str(self.export_dir / "privacy-audit.json"))
            return "\n".join(lines)
        self._worker(action, "PRIVACY AUDIT")

    def run_duplicates(self) -> None:
        def action():
            pairs = find_visual_duplicates(self.paths)
            return "\n".join(f"{a} <-> {b}" for a, b in pairs) if pairs else "No similar pairs"
        self._worker(action, "DUPLICATES")

    def run_clean(self) -> None:
        def action():
            outs = [clean_image(p, self.export_dir) for p in self.paths]
            return f"{len(outs)} -> {self.export_dir}\n" + "\n".join(str(p) for p in outs)
        self._worker(action, "CLEAN EXPORT")

    def run(self) -> None:
        self.root.mainloop()


def run() -> None:
    ImageForgeDesktop().run()


if __name__ == "__main__":
    run()
