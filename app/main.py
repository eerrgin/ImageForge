"""ImageForge — private, offline image inspection and cleanup."""
from pathlib import Path
from threading import Thread

from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.properties import StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.popup import Popup
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput

from app.image_engine import SUPPORTED, audit_batch, clean_image, find_visual_duplicates

KV = r"""
<ForgeRoot>:
    orientation: "vertical"
    padding: dp(14)
    spacing: dp(9)
    canvas.before:
        Color:
            rgba: (.035, .055, .09, 1)
        Rectangle:
            pos: self.pos
            size: self.size
    Label:
        text: "[b]IMAGEFORGE[/b]  [color=55d6be]LOCAL IMAGE LAB[/color]"
        markup: True
        font_size: "22sp"
        size_hint_y: None
        height: dp(42)
        color: (0.92, .96, 1, 1)
    Label:
        text: app.subtitle
        font_size: "12sp"
        size_hint_y: None
        height: dp(32)
        color: (.65, .75, .85, 1)
    BoxLayout:
        size_hint_y: None
        height: dp(46)
        spacing: dp(8)
        Button:
            text: app.pick_text
            on_release: app.pick_files()
        Button:
            text: app.clear_text
            size_hint_x: .55
            on_release: app.clear_files()
    Label:
        text: app.file_summary
        size_hint_y: None
        height: dp(35)
        color: (.75, .9, .95, 1)
    BoxLayout:
        size_hint_y: None
        height: dp(44)
        spacing: dp(8)
        Button:
            text: app.audit_text
            on_release: app.run_audit()
        Button:
            text: app.duplicate_text
            on_release: app.run_duplicates()
    BoxLayout:
        size_hint_y: None
        height: dp(42)
        spacing: dp(8)
        TextInput:
            id: max_edge
            hint_text: app.resize_hint
            input_filter: "int"
            multiline: False
            size_hint_x: .48
        Button:
            text: app.clean_text
            on_release: app.run_clean()
    Label:
        text: app.output_hint
        size_hint_y: None
        height: dp(28)
        color: (.55, .85, .75, 1)
    ScrollView:
        do_scroll_x: False
        Label:
            text: app.result_text
            markup: True
            size_hint_y: None
            height: self.texture_size[1] + dp(24)
            text_size: self.width - dp(12), None
            halign: "left"
            valign: "top"
            color: (.88, .92, .97, 1)
    Label:
        text: "OFFLINE BY DESIGN  •  YOUR FILES STAY ON YOUR DEVICE"
        size_hint_y: None
        height: dp(24)
        font_size: "10sp"
        color: (.35, .65, .68, 1)
"""


class ForgeRoot(BoxLayout):
    pass


class ImageForgeApp(App):
    language = "en"
    files = []
    output_dir = Path.home() / "ImageForge-Export"
    result_text = StringProperty("Select images to inspect metadata, detect visual duplicates or clean files in batches.")
    file_summary = StringProperty("0 images selected")
    subtitle = StringProperty("Private image inspection • metadata cleanup • batch tools")
    pick_text = StringProperty("Choose images")
    clear_text = StringProperty("Clear")
    audit_text = StringProperty("Privacy audit")
    duplicate_text = StringProperty("Find duplicates")
    clean_text = StringProperty("Clean & export")
    resize_hint = StringProperty("Max edge px (optional)")
    output_hint = StringProperty("Exports are saved to your ImageForge-Export folder.")

    def build(self):
        self.title = "ImageForge"
        Builder.load_string(KV)
        self.root = ForgeRoot()
        return self.root

    def pick_files(self):
        chooser = FileChooserListView(path=str(Path.home()), filters=["*"])
        popup = Popup(title="Choose image files", content=chooser, size_hint=(.96, .9))
        buttons = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        choose = Button(text="Add selected")
        cancel = Button(text="Cancel")
        buttons.add_widget(choose)
        buttons.add_widget(cancel)
        panel = BoxLayout(orientation="vertical")
        panel.add_widget(chooser)
        panel.add_widget(buttons)
        popup.content = panel

        def add_files(_):
            selected = [p for p in chooser.selection if Path(p).suffix.lower() in SUPPORTED]
            self.files = list(dict.fromkeys(self.files + selected))
            self._update_summary()
            popup.dismiss()

        choose.bind(on_release=add_files)
        cancel.bind(on_release=popup.dismiss)
        popup.open()

    def clear_files(self):
        self.files = []
        self._update_summary()
        self.result_text = "Selection cleared."

    def _update_summary(self):
        self.file_summary = f"{len(self.files)} image(s) selected"

    def _working(self, function, success_prefix):
        if not self.files:
            self.result_text = "Please choose at least one supported image."
            return
        self.result_text = "Working locally…"

        def task():
            try:
                result = function()
                Clock.schedule_once(lambda _dt: setattr(self, "result_text", success_prefix + result), 0)
            except Exception as error:
                Clock.schedule_once(lambda _dt: setattr(self, "result_text", f"Operation failed: {error}"), 0)
        Thread(target=task, daemon=True).start()

    def run_audit(self):
        def action():
            report = audit_batch(self.files, self.output_dir / "privacy-audit.json")
            lines = [f"{len(report['images'])} image(s) inspected."]
            lines.append(f"GPS metadata detected in: {len(report['gps_files'])} file(s).")
            for item in report["images"]:
                if "error" not in item:
                    flags = ", ".join(item["metadata"].keys()) or "No common EXIF fields found"
                    lines.append(f"• {item['file']} — {item['width']}×{item['height']} — {flags}")
            lines.append(f"Report: {self.output_dir / 'privacy-audit.json'}")
            return "\n".join(lines)
        self._working(action, "[b]PRIVACY AUDIT[/b]\n")

    def run_duplicates(self):
        def action():
            pairs = find_visual_duplicates(self.files)
            return "\n".join([f"Similar: {a} ↔ {b}" for a, b in pairs]) if pairs else "No visually similar pairs found."
        self._working(action, "[b]VISUAL DUPLICATE SCAN[/b]\n")

    def run_clean(self):
        try:
            max_edge = int(self.root.ids.max_edge.text or "0")
        except ValueError:
            max_edge = 0
        def action():
            outputs = [clean_image(path, self.output_dir, max_edge=max_edge) for path in self.files]
            return f"{len(outputs)} clean image(s) exported.\n" + "\n".join(str(p) for p in outputs)
        self._working(action, "[b]CLEAN EXPORT COMPLETE[/b]\n")


if __name__ == "__main__":
    ImageForgeApp().run()
