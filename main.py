import os
import shutil
import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
from datetime import datetime


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ROOT_DIR = os.path.join(BASE_DIR, "virtual_disk")
os.makedirs(ROOT_DIR, exist_ok=True)


class VFSApp:
    def __init__(self, root):
        self.root = root
        self.current_dir = ROOT_DIR
        self.search_query = ""

        self.root.title("VFS Simulator")
        self.root.geometry("1120x700")
        self.root.minsize(900, 560)
        self.root.configure(bg="#f4f6f8")

        self.setup_styles()
        self.build_ui()
        self.refresh()

    def setup_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass

        style.configure("Main.TFrame", background="#f4f6f8")
        style.configure("Header.TFrame", background="#172033")
        style.configure("Sidebar.TFrame", background="#202b40")
        style.configure("Card.TFrame", background="#ffffff")
        style.configure("Status.TFrame", background="#eef1f5")

        style.configure(
            "HeaderTitle.TLabel",
            background="#172033",
            foreground="#ffffff",
            font=("Segoe UI", 16, "bold"),
        )
        style.configure(
            "HeaderSub.TLabel",
            background="#172033",
            foreground="#aeb8c8",
            font=("Segoe UI", 9),
        )
        style.configure(
            "Breadcrumb.TLabel",
            background="#ffffff",
            foreground="#64748b",
            font=("Segoe UI", 10),
        )
        style.configure(
            "Status.TLabel",
            background="#eef1f5",
            foreground="#64748b",
            font=("Segoe UI", 9),
        )
        style.configure(
            "Sidebar.TButton",
            background="#202b40",
            foreground="#dbe5f3",
            font=("Segoe UI", 10),
            borderwidth=0,
            padding=(12, 10),
            anchor="w",
        )
        style.map(
            "Sidebar.TButton",
            background=[("active", "#2c3a54"), ("pressed", "#334563")],
        )
        style.configure(
            "Action.TButton",
            background="#2563eb",
            foreground="#ffffff",
            font=("Segoe UI", 9, "bold"),
            borderwidth=0,
            padding=(12, 8),
        )
        style.map(
            "Action.TButton",
            background=[("active", "#1d4ed8"), ("pressed", "#1e40af")],
        )
        style.configure(
            "Danger.TButton",
            background="#dc2626",
            foreground="#ffffff",
            font=("Segoe UI", 9, "bold"),
            borderwidth=0,
            padding=(12, 8),
        )
        style.map(
            "Danger.TButton",
            background=[("active", "#b91c1c"), ("pressed", "#991b1b")],
        )

    def build_ui(self):
        header = ttk.Frame(self.root, style="Header.TFrame", height=82)
        header.pack(fill="x")
        header.pack_propagate(False)

        title_frame = ttk.Frame(header, style="Header.TFrame")
        title_frame.pack(side="left", fill="y", padx=24)

        ttk.Label(
            title_frame,
            text="VIRTUAL FILE SYSTEM",
            style="HeaderTitle.TLabel",
        ).pack(anchor="w", pady=(17, 0))
        ttk.Label(
            title_frame,
            text="File Management Simulator",
            style="HeaderSub.TLabel",
        ).pack(anchor="w")

        search_frame = ttk.Frame(header, style="Header.TFrame")
        search_frame.pack(side="right", padx=24, pady=20)

        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", self.on_search)
        self.search_entry = tk.Entry(
            search_frame,
            textvariable=self.search_var,
            width=28,
            font=("Segoe UI", 10),
            bg="#263449",
            fg="#ffffff",
            insertbackground="#ffffff",
            relief="flat",
        )
        self.search_entry.pack(ipady=8)
        self.search_entry.insert(0, "")

        body = ttk.Frame(self.root, style="Main.TFrame")
        body.pack(fill="both", expand=True)

        sidebar = ttk.Frame(body, style="Sidebar.TFrame", width=210)
        sidebar.pack(side="left", fill="y")
        sidebar.pack_propagate(False)

        ttk.Label(
            sidebar,
            text="NAVIGASI",
            background="#202b40",
            foreground="#8fa1bb",
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", padx=18, pady=(22, 8))

        ttk.Button(
            sidebar,
            text="  Virtual Disk",
            style="Sidebar.TButton",
            command=self.go_root,
        ).pack(fill="x", padx=8, pady=2)

        ttk.Separator(sidebar, orient="horizontal").pack(fill="x", padx=18, pady=14)

        ttk.Label(
            sidebar,
            text="AKSI",
            background="#202b40",
            foreground="#8fa1bb",
            font=("Segoe UI", 9, "bold"),
        ).pack(anchor="w", padx=18, pady=(2, 8))

        ttk.Button(
            sidebar,
            text="  Buat File",
            style="Sidebar.TButton",
            command=self.create_file,
        ).pack(fill="x", padx=8, pady=2)
        ttk.Button(
            sidebar,
            text="  Buat Folder",
            style="Sidebar.TButton",
            command=self.create_folder,
        ).pack(fill="x", padx=8, pady=2)
        ttk.Button(
            sidebar,
            text="  Muat Ulang",
            style="Sidebar.TButton",
            command=self.refresh,
        ).pack(fill="x", padx=8, pady=2)

        content = ttk.Frame(body, style="Main.TFrame")
        content.pack(side="left", fill="both", expand=True, padx=18, pady=16)

        topbar = ttk.Frame(content, style="Main.TFrame")
        topbar.pack(fill="x", pady=(0, 10))

        back_button = ttk.Button(
            topbar,
            text="Kembali",
            command=self.go_back,
            style="Action.TButton",
        )
        back_button.pack(side="left")

        self.breadcrumb = ttk.Label(
            topbar,
            text="Virtual Disk",
            style="Breadcrumb.TLabel",
        )
        self.breadcrumb.pack(side="left", padx=14)

        toolbar = ttk.Frame(content, style="Card.TFrame")
        toolbar.pack(fill="x", pady=(0, 10), ipady=8)

        ttk.Button(
            toolbar,
            text="Buka",
            command=self.open_selected,
            style="Action.TButton",
        ).pack(side="left", padx=(10, 4), pady=6)
        ttk.Button(
            toolbar,
            text="Rename",
            command=self.rename_selected,
            style="Action.TButton",
        ).pack(side="left", padx=4, pady=6)
        ttk.Button(
            toolbar,
            text="Hapus",
            command=self.delete_selected,
            style="Danger.TButton",
        ).pack(side="left", padx=4, pady=6)

        table_frame = ttk.Frame(content, style="Card.TFrame")
        table_frame.pack(fill="both", expand=True)

        columns = ("name", "type", "size", "modified")
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
        )
        self.tree.heading("name", text="Nama", command=lambda: self.sort_tree("name"))
        self.tree.heading("type", text="Jenis", command=lambda: self.sort_tree("type"))
        self.tree.heading("size", text="Ukuran", command=lambda: self.sort_tree("size"))
        self.tree.heading("modified", text="Dimodifikasi", command=lambda: self.sort_tree("modified"))

        self.tree.column("name", width=330, minwidth=180)
        self.tree.column("type", width=120, minwidth=90)
        self.tree.column("size", width=120, minwidth=90)
        self.tree.column("modified", width=180, minwidth=140)

        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=scrollbar.set)
        self.tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        self.tree.bind("<Double-1>", lambda _event: self.open_selected())
        self.tree.bind("<<TreeviewSelect>>", lambda _event: self.update_status())
        self.tree.tag_configure("folder", foreground="#1d4ed8")

        status = ttk.Frame(self.root, style="Status.TFrame", height=30)
        status.pack(fill="x", side="bottom")
        status.pack_propagate(False)

        self.status_label = ttk.Label(
            status,
            text="",
            style="Status.TLabel",
        )
        self.status_label.pack(side="left", padx=12, pady=6)

    def relative_path(self, path):
        if os.path.abspath(path) == os.path.abspath(ROOT_DIR):
            return "Virtual Disk"
        return "Virtual Disk / " + os.path.relpath(path, ROOT_DIR).replace("\\", " / ")

    def is_valid_name(self, name):
        name = name.strip()
        if not name:
            return None
        if name in (".", "..") or "/" in name or "\\" in name or "\x00" in name:
            messagebox.showerror("Nama tidak valid", "Nama tidak boleh berisi . , .. , / atau \\.")
            return None
        return name

    def on_search(self, *_args):
        self.search_query = self.search_var.get().lower().strip()
        self.refresh()

    def refresh(self):
        for item in self.tree.get_children():
            self.tree.delete(item)

        try:
            entries = os.listdir(self.current_dir)
        except OSError as error:
            messagebox.showerror("Error", str(error))
            entries = []

        count = 0
        for name in sorted(entries, key=str.lower):
            if self.search_query and self.search_query not in name.lower():
                continue

            path = os.path.join(self.current_dir, name)
            is_dir = os.path.isdir(path)
            if is_dir:
                item_type = "Folder"
                size_text = "-"
                tags = ("folder",)
            else:
                item_type = "File"
                size = os.path.getsize(path)
                size_text = self.format_size(size)
                tags = ()

            modified = datetime.fromtimestamp(os.path.getmtime(path)).strftime("%d/%m/%Y %H:%M")
            display_name = name + ("/" if is_dir else "")
            self.tree.insert(
                "",
                "end",
                text=display_name,
                values=(display_name, item_type, size_text, modified),
                tags=tags,
            )
            count += 1

        self.breadcrumb.configure(text=self.relative_path(self.current_dir))
        self.update_status(count)

    def format_size(self, size):
        if size < 1024:
            return f"{size} B"
        if size < 1024 * 1024:
            return f"{size / 1024:.1f} KB"
        return f"{size / (1024 * 1024):.1f} MB"

    def update_status(self, count=None):
        if count is None:
            count = len(self.tree.get_children())
        selection = self.tree.selection()
        if selection:
            values = self.tree.item(selection[0], "values")
            message = f"{count} item  |  Dipilih: {values[0]}"
        else:
            message = f"{count} item"
        self.status_label.configure(text=message)

    def sort_tree(self, column):
        items = list(self.tree.get_children(""))
        if not items:
            return

        reverse = getattr(self, "_sort_reverse", False)
        reverse = not reverse
        self._sort_reverse = reverse
        column_index = {"name": 0, "type": 1, "size": 2, "modified": 3}[column]

        def sort_key(item):
            value = str(self.tree.item(item, "values")[column_index]).lower()
            if column == "size":
                match = next(
                    (name for name in os.listdir(self.current_dir) if name + "/" == value),
                    None,
                )
                if match:
                    return -1
                if value.endswith("kb"):
                    return float(value[:-2]) * 1024
                if value.endswith("mb"):
                    return float(value[:-2]) * 1024 * 1024
                if value.endswith("b"):
                    return float(value[:-1])
                return 0
            return value

        items.sort(key=sort_key, reverse=reverse)
        for index, item in enumerate(items):
            self.tree.move(item, "", index)

    def go_root(self):
        self.current_dir = ROOT_DIR
        self.search_var.set("")
        self.refresh()

    def go_back(self):
        if os.path.abspath(self.current_dir) != os.path.abspath(ROOT_DIR):
            self.current_dir = os.path.dirname(self.current_dir)
            self.search_var.set("")
            self.refresh()

    def create_file(self):
        name = simpledialog.askstring("Buat File", "Masukkan nama file:", parent=self.root)
        name = self.is_valid_name(name) if name is not None else None
        if not name:
            return

        path = os.path.join(self.current_dir, name)
        if os.path.exists(path):
            messagebox.showerror("Error", "Nama sudah digunakan!")
            return

        try:
            with open(path, "w", encoding="utf-8"):
                pass
        except OSError as error:
            messagebox.showerror("Error", str(error))
            return
        self.refresh()

    def create_folder(self):
        name = simpledialog.askstring("Buat Folder", "Masukkan nama folder:", parent=self.root)
        name = self.is_valid_name(name) if name is not None else None
        if not name:
            return

        path = os.path.join(self.current_dir, name)
        if os.path.exists(path):
            messagebox.showerror("Error", "Nama sudah digunakan!")
            return

        try:
            os.makedirs(path)
        except OSError as error:
            messagebox.showerror("Error", str(error))
            return
        self.refresh()

    def selected_name(self):
        selection = self.tree.selection()
        if not selection:
            messagebox.showwarning("Peringatan", "Pilih item terlebih dahulu!")
            return None

        values = self.tree.item(selection[0], "values")
        return str(values[0]).rstrip("/")

    def open_selected(self):
        name = self.selected_name()
        if not name:
            return

        path = os.path.join(self.current_dir, name)
        if os.path.isdir(path):
            self.current_dir = path
            self.search_var.set("")
            self.refresh()
            return

        try:
            with open(path, "r", encoding="utf-8") as file:
                content = file.read()
        except UnicodeDecodeError:
            messagebox.showwarning("Tidak didukung", "File ini bukan file teks UTF-8.")
            return
        except OSError as error:
            messagebox.showerror("Error", str(error))
            return

        editor = tk.Toplevel(self.root)
        editor.title("Open File - " + name)
        editor.geometry("820x560")
        editor.minsize(600, 400)

        text_area = tk.Text(
            editor,
            font=("Consolas", 11),
            bg="#ffffff",
            fg="#1e293b",
            padx=12,
            pady=12,
            wrap="none",
            undo=True,
        )
        text_area.pack(fill="both", expand=True)
        text_area.insert("1.0", content)

        def save_file():
            try:
                with open(path, "w", encoding="utf-8") as file:
                    file.write(text_area.get("1.0", tk.END).rstrip("\n"))
            except OSError as error:
                messagebox.showerror("Error", str(error), parent=editor)
                return
            messagebox.showinfo("Berhasil", "File berhasil disimpan!", parent=editor)
            editor.destroy()
            self.refresh()

        action_frame = tk.Frame(editor, bg="#eef1f5")
        action_frame.pack(fill="x")
        tk.Button(
            action_frame,
            text="Simpan",
            command=save_file,
            bg="#2563eb",
            fg="white",
            activebackground="#1d4ed8",
            activeforeground="white",
            relief="flat",
            padx=16,
            pady=8,
            font=("Segoe UI", 9, "bold"),
        ).pack(side="right", padx=10, pady=8)

    def rename_selected(self):
        name = self.selected_name()
        if not name:
            return

        new_name = simpledialog.askstring(
            "Rename",
            "Nama baru:",
            initialvalue=name,
            parent=self.root,
        )
        new_name = self.is_valid_name(new_name) if new_name is not None else None
        if not new_name or new_name == name:
            return

        old_path = os.path.join(self.current_dir, name)
        new_path = os.path.join(self.current_dir, new_name)
        if os.path.exists(new_path):
            messagebox.showerror("Error", "Nama sudah digunakan!")
            return

        try:
            os.rename(old_path, new_path)
        except OSError as error:
            messagebox.showerror("Error", str(error))
            return
        self.refresh()

    def delete_selected(self):
        name = self.selected_name()
        if not name:
            return

        path = os.path.join(self.current_dir, name)
        if not messagebox.askyesno(
            "Konfirmasi",
            f"Hapus {'folder' if os.path.isdir(path) else 'file'} '{name}'?",
            parent=self.root,
        ):
            return

        try:
            if os.path.isdir(path):
                shutil.rmtree(path)
            else:
                os.remove(path)
        except OSError as error:
            messagebox.showerror("Error", str(error))
            return
        self.refresh()


if __name__ == "__main__":
    window = tk.Tk()
    app = VFSApp(window)
    window.mainloop()
