from __future__ import annotations
import customtkinter as ctk
from simple import euclides
from extended import euclides_extendido, generar_pasos_euclides

COLOR_SHELL = "#c4c0a8"
COLOR_SHELL_DARK = "#8f8c78"
COLOR_SHELL_DARKER = "#5a584a"
COLOR_BEZEL = "#2b2b2b"
COLOR_SCREEN = "#9bbc0f"
COLOR_SCREEN_MID = "#8bac0f"
COLOR_SCREEN_DARK = "#306230"
COLOR_SCREEN_TEXT = "#0f380f"
COLOR_BUTTON = "#3a3a3a"
COLOR_ACCENT_RED = "#8b1a2b"

PIXEL_FONT = "Press Start 2P"
FALLBACK_FONT = "Courier New"


def get_font(size: int, weight: str = "normal") -> ctk.CTkFont:
    """
    Intenta usar una tipografia pixel-art
    de caso contrario, usa una fuente monoespaciada
    """
    try:
        return ctk.CTkFont(family=PIXEL_FONT, size=size, weight=weight)
    except Exception:
        return ctk.CTkFont(family=FALLBACK_FONT, size=size, weight=weight)


class GameBoyApp(ctk.CTk):
    """
    Ventana principal con estetica de consola Game Boy de 8 bits.
    """

    def __init__(self) -> None:
        super().__init__()

        self.title("Algoritmo de Euclides - Grupo 4")
        self.geometry("620x680")
        self.resizable(False, False)
        self.configure(fg_color=COLOR_SHELL_DARKER)

        self._create_widgets()

    def _create_widgets(self) -> None:
        shell = ctk.CTkFrame(
            self,
            fg_color=COLOR_SHELL,
            corner_radius=36,
            border_width=5,
            border_color=COLOR_SHELL_DARK,
        )
        shell.pack(expand=True, fill="both", padx=16, pady=16)

        self._build_top_row(shell)
        self._build_screen(shell)
        self._build_speaker_and_brand(shell)
        self._build_controls(shell)

    def _build_top_row(self, parent: ctk.CTkFrame) -> None:
        top_row = ctk.CTkFrame(parent, fg_color="transparent")
        top_row.pack(fill="x", padx=30, pady=(20, 0))

        power_dot = ctk.CTkFrame(
            top_row,
            width=10,
            height=10,
            corner_radius=5,
            fg_color=COLOR_ACCENT_RED,
        )
        power_dot.pack(side="left", padx=(0, 6))
        power_dot.pack_propagate(False)

        ctk.CTkLabel(
            top_row,
            text="POWER",
            text_color=COLOR_SHELL_DARKER,
            font=get_font(7),
        ).pack(side="left")

    def _build_screen(self, parent: ctk.CTkFrame) -> None:

        bezel = ctk.CTkFrame(
            parent,
            fg_color=COLOR_BEZEL,
            corner_radius=14,
            border_width=2,
            border_color=COLOR_SHELL_DARKER,
        )
        bezel.pack(fill="x", padx=28, pady=(14, 6))

        screen_frame = ctk.CTkFrame(
            bezel,
            fg_color=COLOR_SCREEN_DARK,
            corner_radius=4,
        )
        screen_frame.pack(fill="x", padx=14, pady=14)

        inner_screen = ctk.CTkFrame(
            screen_frame,
            fg_color=COLOR_SCREEN,
            corner_radius=0
        )
        inner_screen.pack(fill="both", expand=True, padx=3, pady=3)

        self.mode_dropdown = ctk.CTkOptionMenu(
            inner_screen,
            values=["Euclides Simple", "Euclides Extendido"],
            command=self._on_mode_change,
            font=get_font(10, "bold"),
            dropdown_font=get_font(10),
            fg_color=COLOR_SCREEN_MID,
            button_color=COLOR_SCREEN_DARK,
            button_hover_color=COLOR_SCREEN_TEXT,
            text_color=COLOR_SCREEN_TEXT,
            dropdown_fg_color=COLOR_SCREEN,
            dropdown_text_color=COLOR_SCREEN_TEXT,
            dropdown_hover_color=COLOR_SCREEN_MID,
            corner_radius=0,
            anchor="w",
        )
        self.mode_dropdown.set("Euclides Simple")
        self.mode_dropdown.pack(fill="x", padx=6, pady=(6, 4))

        self.screen = ctk.CTkTextbox(
            inner_screen,
            fg_color=COLOR_SCREEN,
            text_color=COLOR_SCREEN_TEXT,
            font=get_font(15),
            wrap="word",
            height=300,
            corner_radius=0,
            border_width=0,
        )
        self.screen.pack(fill="both", expand=True, padx=6, pady=(0, 6))
        self.screen._textbox.configure(spacing1=4, spacing2=4, spacing3=4)
        self.screen.insert("1.0", "Ingresa dos numeros")
        self.screen.configure(state="disabled")

    def _build_speaker_and_brand(self, parent: ctk.CTkFrame) -> None:
        row = ctk.CTkFrame(parent, fg_color="transparent")
        row.pack(fill="x", padx=32, pady=(2, 10))

        ctk.CTkLabel(
            row,
            text="MCD SYSTEM",
            text_color=COLOR_SHELL_DARKER,
            font=get_font(8, "bold"),
        ).pack(side="left")

        speaker = ctk.CTkFrame(row, fg_color="transparent")
        speaker.pack(side="right")
        for i in range(4):
            line = ctk.CTkFrame(
                speaker,
                width=3,
                height=14 + (i % 2) * 4,
                corner_radius=2,
                fg_color=COLOR_SHELL_DARKER,
            )
            line.pack(side="left", padx=2)
            line.pack_propagate(False)

    @staticmethod
    def _validate_numeric(value: str) -> bool:
        if value in ("", "-"):
            return True
        if value.startswith("-"):
            return value[1:].isdigit()
        return value.isdigit()

    def _build_controls(self, parent: ctk.CTkFrame) -> None:
        controls_panel = ctk.CTkFrame(parent, fg_color="transparent")
        controls_panel.pack(fill="x", padx=30, pady=(0, 4))

        entry_row = ctk.CTkFrame(controls_panel, fg_color="transparent")
        entry_row.pack(fill="x", pady=4)

        vcmd = (self.register(self._validate_numeric), "%P")

        self.entry_a = ctk.CTkEntry(
            entry_row,
            placeholder_text="a",
            font=get_font(11),
            fg_color=COLOR_SCREEN,
            text_color=COLOR_SCREEN_TEXT,
            border_color=COLOR_SHELL_DARKER,
            corner_radius=6,
            justify="center",
            validate="key",
            validatecommand=vcmd,
        )
        self.entry_a.pack(side="left", expand=True, fill="x", padx=(0, 5))

        self.entry_b = ctk.CTkEntry(
            entry_row,
            placeholder_text="b",
            font=get_font(11),
            fg_color=COLOR_SCREEN,
            text_color=COLOR_SCREEN_TEXT,
            border_color=COLOR_SHELL_DARKER,
            corner_radius=6,
            justify="center",
            validate="key",
            validatecommand=vcmd,
        )
        self.entry_b.pack(side="left", expand=True, fill="x", padx=(5, 0))

        self.calculate_button = ctk.CTkButton(
            controls_panel,
            text="► CALCULAR",
            fg_color=COLOR_BUTTON,
            hover_color="#555555",
            text_color="#f0f0f0",
            font=get_font(11, "bold"),
            corner_radius=8,
            command=self._calculate,
        )
        self.calculate_button.pack(fill="x", pady=(6, 4))

        self.error_label = ctk.CTkLabel(
            controls_panel, text="",
            text_color=COLOR_ACCENT_RED,
            font=get_font(8)
        )
        self.error_label.pack(pady=(0, 20))

    def _on_mode_change(self, mode: str) -> None:
        self._show_on_screen("Ingresa dos numeros")

    def _show_on_screen(self, text: str) -> None:
        self.screen.configure(state="normal")
        self.screen.delete("1.0", "end")
        self.screen.insert("1.0", text)
        self.screen.configure(state="disabled")

    def _calculate(self) -> None:
        self.error_label.configure(text="")
        try:
            a = int(self.entry_a.get())
            b = int(self.entry_b.get())
        except ValueError:
            self.error_label.configure(text="Ingresa numeros enteros validos")
            return

        mode = self.mode_dropdown.get()
        steps: list[str] = [f"MCD({a}, {b})"]

        if mode == "Euclides Simple":
            gcd = euclides(a, b, steps)
        else:
            gcd, x, y = euclides_extendido(a, b)
            pasos_vuelta = generar_pasos_euclides(a, b)

            steps.extend(pasos_vuelta)
            steps.append("\n" + "-" * 28)
            steps.append("Resultado:")
            steps.append(f"{a}*({x}) + {b}*({y}) = {gcd}")
            steps.append(f"MCD = {gcd}")

        self._show_on_screen("\n".join(steps))


def main() -> None:
    ctk.set_appearance_mode("light")
    app = GameBoyApp()
    app.mainloop()


if __name__ == "__main__":
    main()
