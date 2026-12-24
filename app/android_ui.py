"""ImageForge Android UI — original Kivy interface by Ergin Kaplan (2026)."""
from __future__ import annotations

from pathlib import Path
from threading import Thread

from kivy.app import App
from kivy.clock import Clock
from kivy.lang import Builder
from kivy.metrics import dp
from kivy.properties import StringProperty
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.filechooser import FileChooserListView
from kivy.uix.popup import Popup
from kivy.utils import platform

from app.image_engine import (
    SUPPORTED,
    audit_batch,
    clean_image,
    find_visual_duplicates,
    list_images_in_folder,
)

if platform == "android":
    try:
        from android.permissions import Permission, request_permissions

        request_permissions(
            [
                Permission.READ_MEDIA_IMAGES,
                Permission.READ_EXTERNAL_STORAGE,
                Permission.WRITE_EXTERNAL_STORAGE,
            ]
        )
    except Exception:
        pass

KV = r"""
<ForgeRoot>:
    orientation: "vertical"
    padding: dp(12)
    spacing: dp(8)
    canvas.before:
        Color:
            rgba: 0.06, 0.08, 0.10, 1
        Rectangle:
            pos: self.pos
            size: self.size

    BoxLayout:
        size_hint_y: None
        height: dp(40)
        Label:
            text: "[b]IMAGEFORGE[/b]  [color=3dd6c6]GALLERY[/color]"
            markup: True
            font_size: "20sp"
            color: 0.92, 0.95, 1, 1
        Button:
            text: app.language_text
            size_hint_x: 0.22
            on_release: app.toggle_language()

    Label:
        text: app.subtitle
        size_hint_y: None
        height: dp(28)
        font_size: "12sp"
        color: 0.55, 0.65, 0.75, 1

    BoxLayout:
        size_hint_y: None
        height: dp(44)
        spacing: dp(8)
        Button:
            text: app.pick_text
            on_release: app.pick_files()
        Button:
            text: app.folder_text
            on_release: app.pick_folder()
        Button:
            text: app.clear_text
            size_hint_x: 0.4
            on_release: app.clear_files()

    Label:
        text: app.file_summary
        size_hint_y: None
        height: dp(28)
        color: 0.7, 0.88, 0.95, 1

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
        height: dp(44)
        spacing: dp(8)
        Button:
            text: app.clean_text
            on_release: app.run_clean()

    Label:
        text: app.output_hint
        size_hint_y: None
        height: dp(24)
        font_size: "11sp"
        color: 0.45, 0.78, 0.7, 1

    ScrollView:
        do_scroll_x: False
        Label:
            text: app.result_text
            markup: True
            size_hint_y: None
            height: self.texture_size[1] + dp(20)
            text_size: self.width - dp(10), None
            halign: "left"
            valign: "top"
            color: 0.88, 0.92, 0.97, 1

    Label:
        text: app.license_text
        size_hint_y: None
        height: dp(22)
        font_size: "10sp"
        color: 0.3, 0.55, 0.58, 1
"""


class ForgeRoot(BoxLayout):
    pass


class ImageForgeApp(App):
    language = "tr"
    files: list[str] = []
    output_dir = Path.home() / "ImageForge-Export"
    result_text = StringProperty("")
    file_summary = StringProperty("")
    subtitle = StringProperty("")
    pick_text = StringProperty("")
    folder_text = StringProperty("")
    clear_text = StringProperty("")
    audit_text = StringProperty("")
    duplicate_text = StringProperty("")
    clean_text = StringProperty("")
    output_hint = StringProperty("")
    language_text = StringProperty("EN")
    license_text = StringProperty("\u00a9 2026 Ergin Kaplan  \u00b7  MIT  \u00b7  \u00d6zg\u00fcn eser")

    def build(self):
        self.title = "ImageForge"
        Builder.load_string(KV)
        self._apply_language()
        return ForgeRoot()

    def _apply_language(self) -> None:
        if self.language == "tr":
            self.language_text = "EN"
            self.subtitle = "Yerel galeri \u00b7 gizlilik taramas\u0131 \u00b7 temiz d\u0131\u015fa aktarma"
            self.pick_text = "Dosya se\u00e7"
            self.folder_text = "Klas\u00f6r"
            self.clear_text = "Temizle"
            self.audit_text = "Gizlilik"
            self.duplicate_text = "Benzerler"
            self.clean_text = "Temizle & d\u0131\u015fa aktar"
            self.output_hint = "\u00c7\u0131kt\u0131lar ImageForge-Export klas\u00f6r\u00fcne yaz\u0131l\u0131r."
            self.license_text = "\u00a9 2026 Ergin Kaplan  \u00b7  MIT  \u00b7  \u00d6zg\u00fcn eser"
            if not self.files:
                self.result_text = (
                    "Galeriyi ba\u015flatmak i\u00e7in dosya veya klas\u00f6r se\u00e7in.\n"
                    "Gizlilik taramas\u0131 GPS/EXIF kontrol eder; temiz d\u0131\u015fa aktarma metadata siler."
                )
            self.file_summary = f"{len(self.files)} g\u00f6rsel se\u00e7ili"
        else:
            self.language_text = "TR"
            self.subtitle = "Local gallery \u00b7 privacy audit \u00b7 clean export"
            self.pick_text = "Choose files"
            self.folder_text = "Folder"
            self.clear_text = "Clear"
            self.audit_text = "Privacy"
            self.duplicate_text = "Duplicates"
            self.clean_text = "Clean & export"
            self.output_hint = "Exports are written to ImageForge-Export."
            self.license_text = "\u00a9 2026 Ergin Kaplan  \u00b7  MIT  \u00b7  Original work"
            if not self.files:
                self.result_text = (
                    "Choose files or a folder to start.\n"
                    "Privacy audit checks GPS/EXIF; clean export strips metadata."
                )
            self.file_summary = f"{len(self.files)} image(s) selected"

    def toggle_language(self) -> None:
        self.language = "en" if self.language == "tr" else "tr"
        self._apply_language()

    def _update_summary(self) -> None:
        self._apply_language()

    def pick_files(self) -> None:
        start = "/storage/emulated/0" if platform == "android" else str(Path.home())
        chooser = FileChooserListView(path=start, filters=["*"], multiselect=True)
        title = "G\u00f6rsel se\u00e7" if self.language == "tr" else "Choose images"
        popup = Popup(title=title, size_hint=(0.96, 0.9))
        buttons = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        choose = Button(text="Ekle" if self.language == "tr" else "Add")
        cancel = Button(text="\u0130ptal" if self.language == "tr" else "Cancel")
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

    def pick_folder(self) -> None:
        start = "/storage/emulated/0" if platform == "android" else str(Path.home())
        chooser = FileChooserListView(path=start, dirselect=True, filters=["*"])
        title = "Klas\u00f6r se\u00e7" if self.language == "tr" else "Choose folder"
        popup = Popup(title=title, size_hint=(0.96, 0.9))
        buttons = BoxLayout(size_hint_y=None, height=dp(46), spacing=dp(8))
        choose = Button(text="A\u00e7" if self.language == "tr" else "Open")
        cancel = Button(text="\u0130ptal" if self.language == "tr" else "Cancel")
        buttons.add_widget(choose)
        buttons.add_widget(cancel)
        panel = BoxLayout(orientation="vertical")
        panel.add_widget(chooser)
        panel.add_widget(buttons)
        popup.content = panel

        def add_folder(_):
            if chooser.selection:
                folder = chooser.selection[0]
                found = [str(p) for p in list_images_in_folder(folder)]
                self.files = list(dict.fromkeys(self.files + found))
                self._update_summary()
            popup.dismiss()

        choose.bind(on_release=add_folder)
        cancel.bind(on_release=popup.dismiss)
        popup.open()

    def clear_files(self) -> None:
        self.files = []
        self._update_summary()
        self.result_text = "Se\u00e7im temizlendi." if self.language == "tr" else "Selection cleared."

    def _working(self, function, prefix: str) -> None:
        if not self.files:
            self.result_text = (
                "L\u00fctfen en az bir desteklenen g\u00f6rsel se\u00e7in."
                if self.language == "tr"
                else "Please choose at least one supported image."
            )
            return
        self.result_text = "Cihazda i\u015fleniyor\u2026" if self.language == "tr" else "Working locally\u2026"

        def task():
            try:
                result = function()
                Clock.schedule_once(lambda _dt: setattr(self, "result_text", prefix + result), 0)
            except Exception as error:
                Clock.schedule_once(
                    lambda _dt: setattr(self, "result_text", f"Hata / Error: {error}"), 0
                )

        Thread(target=task, daemon=True).start()

    def run_audit(self) -> None:
        def action():
            report = audit_batch(self.files, self.output_dir / "privacy-audit.json")
            if self.language == "tr":
                lines = [
                    f"{len(report['images'])} g\u00f6rsel incelendi.",
                    f"GPS bulunan: {len(report['gps_files'])}.",
                ]
            else:
                lines = [
                    f"{len(report['images'])} image(s) inspected.",
                    f"GPS metadata: {len(report['gps_files'])} file(s).",
                ]
            for item in report["images"]:
                if "error" in item:
                    lines.append(f"\u2022 {item['file']}: {item['error']}")
                else:
                    flags = ", ".join(item["metadata"].keys()) or "\u2014"
                    gps = " [GPS]" if item.get("gps") else ""
                    lines.append(f"\u2022 {item['file']} {item['width']}\u00d7{item['height']}{gps} \u2014 {flags}")
            lines.append(str(self.output_dir / "privacy-audit.json"))
            return "\n".join(lines)

        self._working(action, "[b]PRIVACY AUDIT[/b]\n")

    def run_duplicates(self) -> None:
        def action():
            pairs = find_visual_duplicates(self.files)
            if not pairs:
                return "Benzer \u00e7ift yok." if self.language == "tr" else "No similar pairs found."
            return "\n".join(f"{a} \u2194 {b}" for a, b in pairs)

        self._working(action, "[b]DUPLICATES[/b]\n")

    def run_clean(self) -> None:
        def action():
            outputs = [clean_image(path, self.output_dir) for path in self.files]
            head = (
                f"{len(outputs)} dosya d\u0131\u015fa aktar\u0131ld\u0131.\n"
                if self.language == "tr"
                else f"{len(outputs)} file(s) exported.\n"
            )
            return head + "\n".join(str(p) for p in outputs)

        self._working(action, "[b]CLEAN EXPORT[/b]\n")
