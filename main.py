
import os
import json
import hashlib
from datetime import datetime

from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.textinput import TextInput
from kivy.uix.scrollview import ScrollView
from kivy.uix.popup import Popup


class NotesApp(App):
    def build(self):
        self.title = "Kay's Notes"
        self.data_dir = self.user_data_dir
        self.notes_file = os.path.join(self.data_dir, "notes.json")
        self.pin_file = os.path.join(self.data_dir, "account.json")

        self.notes = self.load_json(self.notes_file, [])
        self.account = self.load_json(self.pin_file, {})
        self.show_login()
        return self.root

    def load_json(self, path, default):
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except:
            return default

    def save_json(self, path, data):
        with open(path, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def hash_pin(self, pin):
        return hashlib.sha256(pin.encode()).hexdigest()

    def button(self, text, callback):
        b = Button(text=text, size_hint_y=None, height=48)
        b.bind(on_release=callback)
        return b

    def show_login(self):
        self.root = BoxLayout(orientation="vertical", padding=25, spacing=12)
        self.root.add_widget(Label(
            text="[b]KAY'S NOTES[/b]",
            markup=True, font_size=28, size_hint_y=None, height=65
        ))

        first_time = "hash" not in self.account
        message = "Buat PIN baru" if first_time else "Masukkan PIN"
        self.root.add_widget(Label(text=message, size_hint_y=None, height=40))

        self.pin_input = TextInput(
            password=True, multiline=False, hint_text="PIN",
            size_hint_y=None, height=50
        )
        self.root.add_widget(self.pin_input)

        self.root.add_widget(self.button(
            "Simpan PIN" if first_time else "Masuk",
            self.login_action
        ))

    def login_action(self, instance):
        pin = self.pin_input.text.strip()
        if not pin.isdigit() or len(pin) < 4:
            self.message("PIN harus berupa angka, minimal 4 digit.")
            return

        if "hash" not in self.account:
            self.account["hash"] = self.hash_pin(pin)
            self.save_json(self.pin_file, self.account)
            self.show_home()
        elif self.hash_pin(pin) == self.account["hash"]:
            self.show_home()
        else:
            self.message("PIN salah. Coba lagi.")

    def message(self, text):
        Popup(
            title="Informasi",
            content=Label(text=text),
            size_hint=(0.85, 0.3)
        ).open()

    def show_home(self):
        self.root = BoxLayout(orientation="vertical", padding=12, spacing=8)

        self.root.add_widget(Label(
            text="[b]KAY'S NOTES[/b]",
            markup=True, font_size=24, size_hint_y=None, height=48
        ))

        self.search = TextInput(
            hint_text="Cari catatan...",
            multiline=False, size_hint_y=None, height=45
        )
        self.search.bind(text=lambda *args: self.refresh_notes())
        self.root.add_widget(self.search)

        self.info = Label(size_hint_y=None, height=35)
        self.root.add_widget(self.info)

        scroll = ScrollView()
        self.note_list = BoxLayout(
            orientation="vertical", spacing=6, size_hint_y=None
        )
        self.note_list.bind(minimum_height=self.note_list.setter("height"))
        scroll.add_widget(self.note_list)
        self.root.add_widget(scroll)

        self.root.add_widget(self.button("Tambah Catatan", self.add_note))
        self.root.add_widget(self.button("Ubah PIN", self.change_pin))
        self.root.add_widget(self.button("Keluar", self.show_login))

        self.refresh_notes()

    def refresh_notes(self):
        self.note_list.clear_widgets()
        keyword = self.search.text.lower() if hasattr(self, "search") else ""

        filtered = [
            (i, n) for i, n in enumerate(self.notes)
            if keyword in n["title"].lower()
            or keyword in n["body"].lower()
        ]

        self.info.text = (
            f"Jumlah catatan: {len(self.notes)} | "
            f"Ditampilkan: {len(filtered)}"
        )

        for index, note in filtered:
            b = Button(
                text=note["title"] + "\n" + note["body"][:65],
                size_hint_y=None, height=70
            )
            b.bind(
                on_release=lambda btn, i=index: self.edit_note(i)
            )
            self.note_list.add_widget(b)

        if self.notes:
            self.info.text += "\nTerbaru: " + self.notes[-1]["title"]

    def add_note(self, instance):
        self.note_popup(None)

    def edit_note(self, index):
        self.note_popup(index)

    def note_popup(self, index):
        editing = index is not None
        note = self.notes[index] if editing else {"title": "", "body": ""}

        layout = BoxLayout(orientation="vertical", padding=10, spacing=8)
        title = TextInput(
            text=note["title"], hint_text="Judul", size_hint_y=None, height=45
        )
        body = TextInput(
            text=note["body"], hint_text="Isi catatan"
        )
        layout.add_widget(title)
        layout.add_widget(body)

        actions = BoxLayout(size_hint_y=None, height=48, spacing=6)
        popup = Popup(
            title="Edit Catatan" if editing else "Catatan Baru",
            content=layout, size_hint=(0.92, 0.8)
        )

        def save_note(instance):
            if not title.text.strip() or not body.text.strip():
                self.message("Judul dan isi catatan harus diisi.")
                return

            data = {
                "title": title.text.strip(),
                "body": body.text.strip(),
                "date": datetime.now().strftime("%d-%m-%Y %H:%M")
            }

            if editing:
                self.notes[index] = data
            else:
                self.notes.append(data)

            self.save_json(self.notes_file, self.notes)
            popup.dismiss()
            self.refresh_notes()

        actions.add_widget(self.button("Simpan", save_note))

        if editing:
            def delete_note(instance):
                self.notes.pop(index)
                self.save_json(self.notes_file, self.notes)
                popup.dismiss()
                self.refresh_notes()

            actions.add_widget(self.button("Hapus", delete_note))

        actions.add_widget(self.button("Batal", lambda x: popup.dismiss()))
        layout.add_widget(actions)
        popup.open()

    def change_pin(self, instance):
        layout = BoxLayout(orientation="vertical", padding=10, spacing=8)
        old_pin = TextInput(
            hint_text="PIN lama", password=True,
            multiline=False, size_hint_y=None, height=45
        )
        new_pin = TextInput(
            hint_text="PIN baru (minimal 4 angka)", password=True,
            multiline=False, size_hint_y=None, height=45
        )
        layout.add_widget(old_pin)
        layout.add_widget(new_pin)

        popup = Popup(
            title="Ubah PIN", content=layout, size_hint=(0.9, 0.45)
        )

        def save_pin(instance):
            if self.hash_pin(old_pin.text) != self.account.get("hash"):
                self.message("PIN lama salah.")
                return
            if not new_pin.text.isdigit() or len(new_pin.text) < 4:
                self.message("PIN baru minimal 4 angka.")
                return

            self.account["hash"] = self.hash_pin(new_pin.text)
            self.save_json(self.pin_file, self.account)
            popup.dismiss()
            self.message("PIN berhasil diubah.")

        layout.add_widget(self.button("Simpan PIN", save_pin))
        layout.add_widget(self.button("Batal", lambda x: popup.dismiss()))
        popup.open()


if __name__ == "__main__":
    NotesApp().run()

