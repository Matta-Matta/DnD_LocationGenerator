
import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import json

from generator import generate_location, format_location, format_markdown


class DnDGenerator:

    def __init__(self, root):

        self.root = root
        self.root.title("D&D Location Generator")
        self.root.geometry("850x750")
        self.root.minsize(650, 550)

        self.location = None

        self.create_interface()

    def create_interface(self):

        title = tk.Label(
            self.root,
            text="D&D LOCATION GENERATOR",
            font=("Arial", 22, "bold")
        )
        title.pack(pady=15)

        settings = tk.Frame(self.root)
        settings.pack(pady=10)

        tk.Label(settings, text="Местность:").grid(
            row=0, column=0, padx=10
        )

        self.terrain = ttk.Combobox(
            settings,
            values=["Лес", "Подземелье", "Город", "Пустошь", "Горы"],
            state="readonly",
            width=18
        )
        self.terrain.current(0)
        self.terrain.grid(row=0, column=1, padx=10)

        tk.Label(settings, text="Опасность:").grid(
            row=0, column=2, padx=10
        )

        self.danger = ttk.Combobox(
            settings,
            values=["Низкая", "Средняя", "Высокая", "Смертельная"],
            state="readonly",
            width=15
        )
        self.danger.current(1)
        self.danger.grid(row=0, column=3, padx=10)

        generate_button = tk.Button(
            self.root,
            text="СОЗДАТЬ ЛОКАЦИЮ",
            font=("Arial", 12, "bold"),
            bg="#4b6745",
            fg="white",
            command=self.generate
        )
        generate_button.pack(pady=10)

        self.output = tk.Text(
            self.root,
            wrap="word",
            font=("Consolas", 10),
            bg="#202020",
            fg="#eeeeee",
            insertbackground="white"
        )
        self.output.pack(
            fill="both",
            expand=True,
            padx=15,
            pady=10
        )

        buttons = tk.Frame(self.root)
        buttons.pack(pady=10)

        tk.Button(
            buttons,
            text="Экспорт TXT",
            width=15,
            command=lambda: self.export("txt")
        ).grid(row=0, column=0, padx=5)

        tk.Button(
            buttons,
            text="Экспорт JSON",
            width=15,
            command=lambda: self.export("json")
        ).grid(row=0, column=1, padx=5)

        tk.Button(
            buttons,
            text="Экспорт Markdown",
            width=18,
            command=lambda: self.export("md")
        ).grid(row=0, column=2, padx=5)

        self.generate()

    def generate(self):

        self.location = generate_location(
            self.terrain.get(),
            self.danger.get()
        )

        self.output.delete("1.0", tk.END)
        self.output.insert(
            tk.END,
            format_location(self.location)
        )

    def export(self, file_type):

        if not self.location:
            messagebox.showwarning(
                "Внимание",
                "Сначала создайте локацию."
            )
            return

        extensions = {
            "txt": (".txt", "Text files"),
            "json": (".json", "JSON files"),
            "md": (".md", "Markdown files")
        }

        extension, description = extensions[file_type]

        path = filedialog.asksaveasfilename(
            defaultextension=extension,
            filetypes=[(description, "*" + extension)],
            initialfile=self.location["name"].replace(" ", "_")
        )

        if not path:
            return

        try:
            if file_type == "json":
                with open(path, "w", encoding="utf-8") as file:
                    json.dump(
                        self.location,
                        file,
                        ensure_ascii=False,
                        indent=4
                    )

            elif file_type == "md":
                with open(path, "w", encoding="utf-8") as file:
                    file.write(format_markdown(self.location))

            else:
                with open(path, "w", encoding="utf-8") as file:
                    file.write(format_location(self.location))

            messagebox.showinfo(
                "Экспорт завершён",
                f"Локация сохранена:\n{path}"
            )

        except OSError as error:
            messagebox.showerror(
                "Ошибка экспорта",
                str(error)
            )


if __name__ == "__main__":

    root = tk.Tk()
    app = DnDGenerator(root)
    root.mainloop()
