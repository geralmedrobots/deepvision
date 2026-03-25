"""
PatientFormScene
================
Builds and manages every widget that belongs to the patient/wound data form:
  • Patient demographics (sex, age, pathologies)
  • Wound metadata (type, dressing, debridement, duration, capture moment)
  • Date / time entries
  • Comment text area
  • Submit / Cancel buttons
"""

import tkinter as tk
import tkinter.font
from tkinter import ttk


class PatientFormScene:
    """Owns all patient-data form widgets."""

    def __init__(self, window: tk.Tk, controller) -> None:
        self._window = window
        self._ctrl = controller
        self._build()

    # ------------------------------------------------------------------
    # Build
    # ------------------------------------------------------------------

    def _build(self) -> None:
        ctrl = self._ctrl
        win = self._window

        # Top-level frames (gridded by AppController / ROI scene)
        self.ferida_frame = tk.Frame(win)
        self.imagem_frame = tk.LabelFrame(
            self.ferida_frame, text="Imagem capturada", height=720, width=1280
        )
        self.form_frame = tk.Frame(win)

        # ---- Date / Time ----
        self.data_hora_frame = tk.LabelFrame(
            self.ferida_frame, text="Data e hora da recolha"
        )
        self.data_label = tk.Label(
            self.data_hora_frame, text="Data (dd/mm/aaaa)", font=("Segoe UI", 13)
        )
        self.data_entry = tk.Entry(self.data_hora_frame, font=("Segoe UI", 13))

        self.hora_label = tk.Label(
            self.data_hora_frame, text="Hora (hh:mm)", font=("Segoe UI", 13)
        )
        self.hora_entry = tk.Entry(self.data_hora_frame, font=("Segoe UI", 13))

        # ---- Patient data ----
        self.dados_frame = tk.LabelFrame(self.form_frame, text="Dados do paciente")

        self.id_ferida_label = tk.Label(
            self.dados_frame, text="ID da ferida", font=("Segoe UI", 13)
        )
        self.id_ferida_entry = tk.Entry(
            self.dados_frame, font=("Segoe UI", 13), width=27
        )
        self.id_ferida_entry.bind("<Button-1>", ctrl.pop_up_keyboard)

        self.sexo_label = tk.Label(
            self.dados_frame, text="Sexo", font=("Segoe UI", 13)
        )
        self.sexo_combobox = ttk.Combobox(
            self.dados_frame,
            width=25,
            values=["Feminino", "Masculino"],
            state="readonly",
            font=("Segoe UI", 13),
        )

        self.idade_label = tk.Label(
            self.dados_frame, text="Idade", font=("Segoe UI", 13)
        )
        self.idade_entry = tk.Entry(
            self.dados_frame,
            validate="key",
            validatecommand=(
                win.register(
                    lambda valor: (
                        True
                        if valor == ""
                        else (
                            valor
                            if valor.isdigit() and 0 <= int(valor) <= 120
                            else False
                        )
                    )
                ),
                "%P",
            ),
            font=("Segoe UI", 13),
            width=27,
        )
        self.idade_entry.bind("<Button-1>", ctrl.pop_up_keyboard)

        self.patologias_label = tk.Label(
            self.dados_frame, text="Patologias relevantes", font=("Segoe UI", 13)
        )
        self.patologias_entry = ttk.Combobox(
            self.dados_frame,
            values=[
                "Nenhuma",
                "Patologias metabólicas",
                "Doenças cardiovasculares",
                "Doenças vasculares periféricas",
                "Doenças respiratórias",
                "Doenças neurológicas",
                "Doenças infeciosas e imunológicas",
                "Doenças renais e hepáticas",
                "Fatores iatrogénicos e terapêuticos",
                "Fatores sistémicos",
                "Fatores comportamentais",
                "Fatores contextuais",
            ],
            state="readonly",
            font=("Segoe UI", 13),
            width=25,
        )

        self.tipo_label = tk.Label(
            self.dados_frame,
            text="Etiologia          \ne tipo da ferida",
            font=("Segoe UI", 13),
        )
        self.tipo_entry = ttk.Combobox(
            self.dados_frame,
            values=[
                "Pressão", "Arterial", "Venosa", "Mista",
                "Diabética", "Cirúrgica", "Traumática", "Tumoral", "Outras",
            ],
            state="readonly",
            font=("Segoe UI", 13),
            width=25,
        )

        self.aposito_label = tk.Label(
            self.dados_frame,
            text="Tipo de apósito\n(Retirado)",
            font=("Segoe UI", 13),
        )
        self.aposito_combobox = ttk.Combobox(
            self.dados_frame,
            values=[
                "Clorohexidina", "Mel", "Iodopovidona", "Prata",
                "Cloreto de Dialquil Carbamoil", "Outro",
            ],
            state="readonly",
            font=("Segoe UI", 13),
            width=25,
        )

        self.momento_captura_label = tk.Label(
            self.dados_frame, text="Momento de captura", font=("Segoe UI", 13)
        )
        self.momento_captura_combobox = ttk.Combobox(
            self.dados_frame,
            values=["Antes da limpeza", "Após limpeza", "Após desbridamento"],
            state="readonly",
            font=("Segoe UI", 13),
            width=25,
        )

        self.desbridamento_label = tk.Label(
            self.dados_frame,
            text="Realizou            \nDesbridamento?",
            font=("Segoe UI", 13),
        )
        self.desbridamento_combobox = ttk.Combobox(
            self.dados_frame,
            values=["Não", "Autolítico", "Mecânico", "Cirúrgico", "Enzimático"],
            state="readonly",
            font=("Segoe UI", 13),
            width=25,
        )

        self.tempo_ferida_label = tk.Label(
            self.dados_frame, text="Tempo de ferida?", font=("Segoe UI", 13)
        )
        self.tempo_ferida_combobox = ttk.Combobox(
            self.dados_frame,
            values=[">6 semanas", "Desconhecido"],
            state="readonly",
            font=("Segoe UI", 13),
            width=25,
        )

        self.comentario_button_label = tk.Label(
            self.dados_frame, text="Comentário", font=("Segoe UI", 13)
        )
        self.comentario_text = tk.Text(
            self.dados_frame,
            width=30,
            height=25,
            font=tkinter.font.Font(family="Arial", size=11),
        )
        self.comentario_text.bind("<Button-1>", ctrl.pop_up_keyboard)

        # ---- Form action buttons ----
        self.submeter_button = tk.Button(
            self.form_frame,
            text="Submeter Informação",
            command=ctrl.enter_data,
            font=("Segoe UI", 12, "bold"),
            bg="#8fd19e",
        )
        self.cancelar_form_button = tk.Button(
            self.form_frame,
            text="Cancelar",
            command=ctrl.cancelar,
            bg="#d9534f",
            width=10,
            height=2,
            font=("Segoe UI", 12, "bold"),
        )
        self.clean_button = tk.Button(
            self.form_frame,
            text="Limpar",
            command=ctrl.clean_roi,
            width=10,
            height=2,
            font=("Segoe UI", 12, "bold"),
        )
        self.voltar_atras_button = tk.Button(
            self.form_frame,
            text="Voltar Atrás",
            command=ctrl.voltar_atras,
            bg="red",
            width=10,
            height=3,
            font=("Segoe UI", 12, "bold"),
        )

        # Stage advance buttons
        self.background_button = tk.Button(
            self.form_frame,
            text="Avançar",
            command=ctrl.mostrar_ferida,
            bg="#8fd19e",
            width=10, height=3,
            font=("Segoe UI", 12, "bold"),
        )
        self.ferida_button = tk.Button(
            self.form_frame,
            text="Avançar",
            command=ctrl.mostrar_necrotico,
            bg="#8fd19e",
            width=10, height=3,
            font=("Segoe UI", 12, "bold"),
        )
        self.necrotico_button = tk.Button(
            self.form_frame,
            text="Avançar",
            command=ctrl.mostrar_infetado,
            bg="#8fd19e",
            width=10, height=3,
            font=("Segoe UI", 12, "bold"),
        )
        self.infetado_button = tk.Button(
            self.form_frame,
            text="Avançar",
            command=ctrl.mostrar_sao,
            bg="#8fd19e",
            width=10, height=3,
            font=("Segoe UI", 12, "bold"),
        )
        self.sao_button = tk.Button(
            self.form_frame,
            text="Avançar",
            command=lambda: ctrl.regen_form_scene(1),
            bg="#8fd19e",
            width=10, height=3,
            font=("Segoe UI", 12, "bold"),
        )

        # ROI stage label
        self.roi_stringvar = tk.StringVar()
        self.roi_label = tk.Label(
            textvariable=self.roi_stringvar,
            wraplength=100,
            font=("Segoe UI", 13),
            width=10,
        )

        # Cancel from comment screen
        self.cancelar_comentario_button = tk.Button(
            text="Cancelar",
            command=ctrl.cancelar,
            width=18, height=2,
            font=("Segoe UI", 12, "bold"),
            bg="#d9534f",
        )

        # Grid weight configuration
        self._window.grid_columnconfigure(0, weight=1)
        self.form_frame.grid_columnconfigure(0, weight=1)
        self.data_hora_frame.grid_columnconfigure(1, weight=1)
        self.dados_frame.grid_columnconfigure(1, weight=1)
        self._window.grid_rowconfigure(0, weight=1)
        self.form_frame.grid_rowconfigure(0, weight=1)
        self.form_frame.grid_rowconfigure(1, weight=1)

    # ------------------------------------------------------------------
    # Data helpers
    # ------------------------------------------------------------------

    def collect(self) -> dict:
        """Return all form field values as a plain dict."""
        return {
            "data":             self.data_entry.get(),
            "hora":             self.hora_entry.get(),
            "sexo":             self.sexo_combobox.get(),
            "idade":            self.idade_entry.get(),
            "patologias":       self.patologias_entry.get(),
            "tipo_ferida":      self.tipo_entry.get(),
            "id_ferida":        self.id_ferida_entry.get(),
            "tipo_aposito":     self.aposito_combobox.get(),
            "momento de captura": self.momento_captura_combobox.get(),
            "desbridamento":    self.desbridamento_combobox.get(),
            "tempo de ferida":  self.tempo_ferida_combobox.get(),
            "comentario":       self.comentario_text.get("1.0", tk.END),
        }

    def validate(self, localizacao: list[str]) -> list[str]:
        """
        Return a list of missing mandatory field names.
        An empty list means the form is fully filled.
        """
        d = self.collect()
        missing: list[str] = []
        checks = [
            ("data",             "Data"),
            ("hora",             "Hora"),
            ("sexo",             "Sexo"),
            ("idade",            "Idade"),
            ("tipo_ferida",      "Tipo/Etiologia da ferida"),
            ("id_ferida",        "ID da ferida"),
            ("tipo_aposito",     "Tipo de apósito"),
            ("momento de captura", "Momento de captura"),
            ("desbridamento",    "Realizou Desbridamento?"),
            ("tempo de ferida",  "Tempo de ferida?"),
        ]
        for key, label in checks:
            if not d.get(key):
                missing.append(label)
        if not localizacao:
            missing.append("Localização Anatómica")
        return missing

    def populate_from_dict(self, data: dict) -> None:
        """Fill all widgets from a previously-saved record dict."""
        self.data_entry.insert(0, data.get("data", ""))
        self.hora_entry.insert(0, data.get("hora", ""))
        self.sexo_combobox.set(data.get("sexo", ""))
        self.idade_entry.insert(0, data.get("idade", ""))
        self.tipo_entry.set(data.get("tipo_ferida", ""))
        self.patologias_entry.set(data.get("patologias", ""))
        self.id_ferida_entry.insert(0, data.get("id_ferida", ""))
        self.momento_captura_combobox.set(data.get("momento de captura", ""))
        self.desbridamento_combobox.set(data.get("desbridamento", ""))
        self.aposito_combobox.set(data.get("tipo_aposito", ""))
        self.tempo_ferida_combobox.set(data.get("tempo de ferida", ""))
        self.comentario_text.insert("1.0", data.get("comentario", ""))

    def reset(self) -> None:
        """Clear every widget back to its empty / default state."""
        self.data_entry.delete(0, tk.END)
        self.hora_entry.delete(0, tk.END)
        self.sexo_combobox.set("")
        self.idade_entry.delete(0, tk.END)
        self.patologias_entry.set("")
        self.tipo_entry.set("")
        self.aposito_combobox.set("")
        self.momento_captura_combobox.set("")
        self.desbridamento_combobox.set("")
        self.tempo_ferida_combobox.set("")
        self.id_ferida_entry.delete(0, tk.END)
        self.comentario_text.delete("1.0", tk.END)

    # ------------------------------------------------------------------
    # Grid layout (for the form data widgets inside dados_frame)
    # ------------------------------------------------------------------

    def grid_dados_widgets(self) -> None:
        """Place all patient-data widgets into dados_frame."""
        self.sexo_label.grid(row=0, column=0, sticky="w", padx=5, pady=2)
        self.sexo_combobox.grid(row=0, column=1, sticky="w", padx=5, pady=2, columnspan=2)

        self.idade_label.grid(row=1, column=0, sticky="w", padx=5, pady=2)
        self.idade_entry.grid(row=1, column=1, sticky="w", padx=5, pady=2, columnspan=2)

        self.patologias_label.grid(row=2, column=0, sticky="w", padx=5, pady=2)
        self.patologias_entry.grid(row=2, column=1, sticky="w", padx=5, pady=2, columnspan=2)

        self.id_ferida_label.grid(row=3, column=0, sticky="w", padx=5, pady=2)
        self.id_ferida_entry.grid(row=3, column=1, sticky="w", padx=5, pady=2, columnspan=2)

        self.tipo_label.grid(row=4, column=0, sticky="w", padx=5, pady=2)
        self.tipo_entry.grid(row=4, column=1, sticky="w", padx=5, pady=2, columnspan=2)

        self.tempo_ferida_label.grid(row=5, column=0, sticky="w", padx=5, pady=2)
        self.tempo_ferida_combobox.grid(row=5, column=1, sticky="w", padx=5, pady=2, columnspan=2)

        self.aposito_label.grid(row=6, column=0, sticky="w", padx=5, pady=2)
        self.aposito_combobox.grid(row=6, column=1, sticky="w", padx=5, pady=2, columnspan=2)

        self.momento_captura_label.grid(row=7, column=0, sticky="w", padx=5, pady=2)
        self.momento_captura_combobox.grid(row=7, column=1, sticky="w", padx=5, pady=2, columnspan=2)

        self.desbridamento_label.grid(row=8, column=0, sticky="w", padx=5, pady=2)
        self.desbridamento_combobox.grid(row=8, column=1, sticky="w", padx=5, pady=2, columnspan=2)

        self.comentario_button_label.grid(row=9, column=0, sticky="wn", padx=5, pady=2)
        self.comentario_text.grid(row=9, column=1, sticky="ews", padx=5, pady=2, columnspan=2)
