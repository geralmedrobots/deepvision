"""
AppController
=============
Thin orchestrator that ties CameraManager, FileRepository, AnatomicalSelector,
ROIEditor, CameraScene and PatientFormScene together.

All business-logic that requires knowledge of more than one component lives
here; each component handles only its own domain.
"""

import subprocess
import tkinter as tk
from tkinter import messagebox
from time import localtime, strftime

import cv2
import numpy as np
from PIL import Image, ImageTk

from biovision.camera_manager import CameraManager
from biovision.file_repository import FileRepository
from biovision.anatomical_selector import AnatomicalSelector
from biovision.roi_editor import ROIEditor
from biovision.scenes.camera_scene import CameraScene
from biovision.scenes.form_scene import PatientFormScene


class AppController:
    """
    Top-level application controller.

    Instantiate once with the root Tk window; the constructor sets up
    hardware, builds all scenes, and starts the frame-update loop.
    """

    def __init__(self, window: tk.Tk) -> None:
        self.window = window
        self.window.attributes("-fullscreen", True)
        self.window.bind("<Escape>", lambda _: self.window.destroy())

        # ---- Subsystems ----
        self.camera = CameraManager()
        self.repo = FileRepository()
        self.anatomical = AnatomicalSelector()
        self.roi = ROIEditor()

        # ---- Hardware init ----
        self.camera.setup_pipeline()
        self.camera.setup_webcam()
        self.repo.setup_path()

        # ---- Distance-check toggle ----
        self._check_distance: bool = True

        # ---- Build scenes ----
        self.cam_scene = CameraScene(window, self)
        self.form_scene = PatientFormScene(window, self)

        # ---- Attach ROI canvas to imagem_frame ----
        self.roi.build(self.form_scene.imagem_frame)
        # Attach anatomical selector
        self._regiao_frame = self.anatomical.build(self.form_scene.form_frame)

        # ---- Show camera view ----
        self.regen_camera_scene()
        self.update_image()

    # ==========================================================================
    # Utility
    # ==========================================================================

    def pop_up_keyboard(self, _event=None) -> None:
        subprocess.Popen(
            "c:/program files/common files/microsoft shared/ink/tabtip.exe",
            stdout=subprocess.PIPE,
            shell=True,
        )

    def _forget_all(self, *widgets) -> None:
        for w in widgets:
            for child in w.grid_slaves():
                child.grid_forget()

    # ==========================================================================
    # Camera-scene helpers
    # ==========================================================================

    def count_pu(self) -> None:
        pu_hex = FileRepository.get_pu_hexdigest(self.cam_scene.pu_entry.get())
        id_v = self.cam_scene.id_combobox.get()
        count = self.repo.count_pu(pu_hex, id_v)
        self.cam_scene.pu_stringvar.set(count)

    def set_ids(self) -> None:
        pu_hex = FileRepository.get_pu_hexdigest(self.cam_scene.pu_entry.get())
        ids = self.repo.get_ids_for_pu(pu_hex)
        self.cam_scene.id_combobox.config(values=ids)

    def toggle_distance(self) -> None:
        self._check_distance = not self._check_distance

    # ==========================================================================
    # Scene transitions
    # ==========================================================================

    def regen_camera_scene(self) -> None:
        """Clear all widgets and show the live-camera scene."""
        self._forget_all(self.window, self.form_scene.form_frame)
        self.cam_scene.show()
        # Hide date/time frame (may have been shown from form)
        self.form_scene.data_hora_frame.grid_forget()

    def take_photo(self) -> None:
        """Capture a still frame and move to the ROI annotation scene."""
        timestamp = strftime("%Y-%m-%d_%H-%M-%S", localtime())
        self.repo.latest_photo_name = timestamp

        a, m, d = timestamp.split("_")[0].split("-")
        h, mi, _ = timestamp.split("_")[1].split("-")

        # Store captured images in the camera manager (already updated by update_image)
        self._taken_photo = self.camera.tablet_colour.copy()
        self._rgb_photo = cv2.rotate(self.camera.color_image.copy(), cv2.ROTATE_180)
        self._depth_taken = cv2.rotate(self.camera.depth_image.copy(), cv2.ROTATE_180)

        # Pre-fill date and time
        self.form_scene.data_entry.insert("0", f"{d}/{m}/{a}")
        self.form_scene.hora_entry.insert("0", f"{h}:{mi}")

        self._forget_all(self.window)
        self.roi_scene()

    # ==========================================================================
    # ROI scene
    # ==========================================================================

    def roi_scene(self) -> None:
        """Show the ROI drawing canvas with the Background stage active."""
        fs = self.form_scene

        # Load image into editor
        self.roi.load_image(self._taken_photo)

        # Layout
        fs.ferida_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        fs.form_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        fs.imagem_frame.grid(row=0, column=0, sticky="news", padx=20, pady=5)

        self.roi.canvas.config(
            width=self.roi.image_tk.width(),
            height=self.roi.image_tk.height(),
        )
        self.roi.canvas.create_image(0, 0, anchor="nw", image=self.roi.image_tk)
        self.roi.canvas.image = self.roi.image_tk
        self.roi.canvas.grid(row=0, column=0)

        # Bind drawing to background stage
        self.roi.activate_stage("background", self.roi.canvas)

        # Buttons
        fs.roi_label.grid(row=0, column=1, sticky="we", padx=20)
        fs.roi_stringvar.set("Selecionar Background")
        fs.background_button.grid(row=1, column=1, sticky="w", padx=20)
        fs.cancelar_form_button.grid(row=3, column=1, sticky="ew", padx=20)
        fs.clean_button.grid(row=4, column=1, padx=20)

    def mostrar_ferida(self) -> None:
        self._advance_roi_stage("ferida", "Selecionar bordas da ferida")
        fs = self.form_scene
        fs.background_button.grid_forget()
        fs.voltar_atras_button.grid(row=0, column=1, pady=0, padx=20, sticky="w")
        fs.ferida_button.grid(row=1, column=1, pady=0, padx=20, sticky="w")

    def mostrar_necrotico(self) -> None:
        self._advance_roi_stage("necrotico", "Selecionar bordas do tecido necrotico")
        fs = self.form_scene
        fs.ferida_button.grid_forget()
        fs.necrotico_button.grid(row=1, column=1, pady=0, padx=20, sticky="w")

    def mostrar_infetado(self) -> None:
        self._advance_roi_stage("infetado", "Selecionar bordas do tecido infetado")
        fs = self.form_scene
        fs.necrotico_button.grid_forget()
        fs.infetado_button.grid(row=1, column=1, pady=0, padx=20, sticky="w")

    def mostrar_sao(self) -> None:
        self._advance_roi_stage("sao", "Selecionar bordas do tecido são")
        fs = self.form_scene
        fs.infetado_button.grid_forget()
        fs.sao_button.grid(row=1, column=1, pady=0, padx=20, sticky="w")

    def _advance_roi_stage(self, next_stage: str, label: str) -> None:
        """Commit the current stage mask and switch to *next_stage*."""
        # Commit the previous stage
        self.roi.create_mask()

        self.roi.activate_stage(next_stage, self.roi.canvas)
        self.roi.canvas.delete("all")
        self.roi.canvas.create_image(0, 0, anchor="nw", image=self.roi.image_tk)
        self.roi.canvas.image = self.roi.image_tk

        self.form_scene.roi_stringvar.set(label)

    def voltar_atras(self) -> None:
        """Step back one ROI stage."""
        stage = self.roi.current_stage
        fs = self.form_scene
        stage_map = {
            "ferida":    ("background", lambda: (fs.voltar_atras_button.grid_forget(),
                                                  fs.ferida_button.grid_forget(),
                                                  self.roi_scene())),
            "necrotico": ("ferida",     lambda: (fs.necrotico_button.grid_forget(),
                                                  self.mostrar_ferida())),
            "infetado":  ("necrotico",  lambda: (fs.infetado_button.grid_forget(),
                                                  self.mostrar_necrotico())),
            "sao":       ("infetado",   lambda: (fs.sao_button.grid_forget(),
                                                  self.mostrar_infetado())),
        }
        if stage in stage_map:
            _prev, action = stage_map[stage]
            # Clear points for this stage before going back
            self.roi._points[stage] = []
            action()

    def clean_roi(self) -> None:
        self.roi.clean_lines()

    # ==========================================================================
    # Form scene
    # ==========================================================================

    def regen_form_scene(self, arg: int) -> None:
        """
        Show the full patient data form.

        arg == 0  → Re-opening an existing record (don't pre-fill from camera data).
        arg == 1  → Fresh submission after ROI annotation.
        """
        if arg == 1 and self.roi.roi_sao:
            self.roi.create_mask("sao")

        fs = self.form_scene

        # Hide ROI-stage buttons and navigation
        for btn in (
            fs.clean_button, fs.voltar_atras_button,
            fs.ferida_button, fs.necrotico_button,
            fs.background_button, fs.infetado_button, fs.sao_button,
        ):
            btn.grid_forget()

        # Layout frames
        fs.ferida_frame.grid(row=0, column=0, sticky="nsew", padx=10, pady=10)
        fs.imagem_frame.grid(row=0, column=0, sticky="news", padx=20, pady=5)

        # Show a small preview of the captured image
        self.roi.canvas.unbind("<B1-Motion>")
        self.roi.canvas.delete("all")
        self.roi.canvas.config(width=500, height=380)
        small_img = ImageTk.PhotoImage(
            Image.fromarray(
                cv2.cvtColor(
                    np.array(self.roi._source_image.resize((500, 380), Image.Resampling.LANCZOS)),
                    cv2.COLOR_BGR2RGB,
                )
            )
        )
        self.roi.canvas.grid(row=0, column=0)
        self.roi.canvas.create_image(0, 0, anchor="nw", image=small_img)
        self.roi.canvas.image = small_img

        # form_frame
        fs.form_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)

        if arg != 0:
            fs.roi_label.grid_forget()
            # Pre-fill wound ID from the camera-scene combobox
            fs.id_ferida_entry.insert(0, self.cam_scene.id_combobox.get())

            # Pre-fill patient data from the most-recent matching record
            pu_hex = FileRepository.get_pu_hexdigest(self.cam_scene.pu_entry.get())
            for stem in self.repo.list_record_stems():
                try:
                    record = self.repo.load_record(stem)
                except Exception:
                    continue
                if record.get("pu") == pu_hex:
                    fs.sexo_combobox.set(record.get("sexo", ""))
                    fs.idade_entry.insert(0, record.get("idade", ""))
                    fs.patologias_entry.set(record.get("patologias", ""))
                    if record.get("id_ferida") == self.cam_scene.id_combobox.get():
                        fs.tipo_entry.set(record.get("tipo_ferida", ""))
                        fs.aposito_combobox.set(record.get("tipo_aposito", ""))
                        fs.tempo_ferida_combobox.set(record.get("tempo de ferida", ""))
                        self.anatomical.set_locations(record.get("localizacao", []))
                    break

        # Anatomical selector
        self._regiao_frame.grid(column=2, row=0, sticky="nsew", padx=20, pady=5)
        self.anatomical.canvas.grid(column=0, row=0)
        self.anatomical.redraw()

        # Date/time
        fs.data_hora_frame.grid(row=3, column=0, sticky="new", padx=20, pady=5)
        fs.data_label.grid(row=0, column=0, sticky="new", padx=5, pady=2)
        fs.data_entry.grid(row=0, column=1, sticky="ew", padx=5, pady=2)
        fs.hora_label.grid(row=1, column=0, sticky="new", padx=5, pady=2)
        fs.hora_entry.grid(row=1, column=1, sticky="ew", padx=5, pady=2)

        # Patient data
        fs.dados_frame.grid(row=0, column=1, sticky="news", padx=0, pady=5)
        fs.grid_dados_widgets()

        # Submit / cancel
        fs.submeter_button.grid(row=1, column=1, pady=10, sticky="sew", padx=20)
        fs.cancelar_form_button.grid(row=2, column=1, sticky="sew", padx=20)

    # ==========================================================================
    # Data submission
    # ==========================================================================

    def enter_data(self) -> None:
        """Validate and save the complete patient record."""
        fs = self.form_scene
        localizacao = self.anatomical.get_selected_locations()
        missing = fs.validate(localizacao)

        if missing:
            messagebox.showwarning(
                title="Campos em falta",
                message="Por favor preencha os seguintes campos:\n- " + "\n- ".join(missing),
            )
            return

        form_data = fs.collect()
        pu = FileRepository.get_pu_hexdigest(self.cam_scene.pu_entry.get())

        dados = {
            **form_data,
            "pu": pu,
            "localizacao": localizacao,
            "roi tecido intacto":  self.roi.roi_background,
            "roi da ferida":       self.roi.roi_ferida,
            "roi tecido necrotico": self.roi.roi_necrotico,
            "roi infetado":        self.roi.roi_infetado,
            "roi tecido sao":      self.roi.roi_sao,
        }

        # Save to disk
        self.repo.save_record(
            dados,
            self.repo.latest_photo_name,
            self._rgb_photo,
            self._depth_taken,
            self._taken_photo,
            self.roi.images_for_mixed_roi,
        )

        # Update PU counter
        if self.cam_scene.pu_entry["state"] != "disabled":
            self.repo.increment_pu_count(pu, form_data["id_ferida"])

        # Reset all state
        fs.reset()
        self.anatomical.reset()
        self.roi.reset_all()
        self.cam_scene.pu_entry.delete(0, tk.END)
        self.roi.canvas.delete("all")
        self._forget_all(self.window, fs.form_frame)
        self.regen_camera_scene()
        messagebox.showinfo(title="Imagem capturada", message="Imagem capturada com sucesso")

    def cancelar(self) -> None:
        """Cancel the current operation and return to the camera scene."""
        fs = self.form_scene
        fs.reset()
        self.anatomical.reset()
        try:
            self.roi.canvas.delete("all")
        except Exception:
            pass
        self._forget_all(self.window, fs.form_frame)
        self.regen_camera_scene()

    # ==========================================================================
    # Comment / review scene
    # ==========================================================================

    def regen_comentar(self) -> None:
        """Show the image-review slider screen."""
        self._forget_all(self.window)

        photos = self.repo.records_needing_comment()
        listimg = [
            ImageTk.PhotoImage(
                image=Image.open(self.repo.path + "/" + p).resize((1280, 720))
            )
            for p in photos
        ]

        current_photo = tk.StringVar()
        tk.Label(self.window, textvariable=current_photo).grid(
            column=0, row=1, sticky="nws"
        )

        canvas = tk.Canvas(self.window, width=1280, height=720)
        canvas.grid(column=0, row=0, sticky="w")

        def show_img(i: str) -> None:
            canvas.delete("image")
            idx = int(i) - 1
            if 0 <= idx < len(photos):
                current_photo.set(photos[idx])
                canvas.create_window(
                    20, 20,
                    anchor="nw",
                    window=tk.Button(
                        canvas,
                        text=photos[idx],
                        image=listimg[idx],
                        command=lambda: self.reopen(photos[idx]),
                        anchor="nw",
                    ),
                    tags="image",
                )

        scale = tk.Scale(
            master=self.window,
            orient="vertical",
            from_=1,
            to=max(len(listimg), 1),
            resolution=1,
            showvalue=False,
            command=show_img,
            cursor="arrow",
            width=40,
        )
        scale.grid(column=1, row=0, sticky="nws")
        show_img("1")

        self.form_scene.cancelar_comentario_button.grid(
            column=1, row=2, sticky="nws", padx=10, pady=10
        )

    def reopen(self, filename: str) -> None:
        """Open an existing wound record for editing."""
        stem = filename[:-4]  # remove .png extension
        self._reopen_stem = stem

        self._forget_all(self.window, self.form_scene.form_frame)

        fs = self.form_scene
        fs.ferida_frame.grid(row=0, column=0)
        fs.form_frame.grid(row=0, column=1, sticky="nsew", padx=10, pady=10)
        fs.imagem_frame.grid(row=0, column=0, rowspan=3, sticky="nw", padx=20, pady=5)

        img = Image.open(self.repo.path + "/" + filename)
        img_tk = ImageTk.PhotoImage(image=img.resize((480, 360)))

        # Re-create the ROI canvas for re-open (avoids stale state)
        roi_canvas = tk.Canvas(fs.imagem_frame)
        self.roi.canvas = roi_canvas
        roi_canvas.grid(row=0, column=0)
        roi_canvas.create_image(0, 0, anchor="nw", image=img_tk)
        roi_canvas.image = img_tk

        # Also store the source image for saving purposes
        self.roi._source_image = img
        self.repo.latest_photo_name = ""

        record = self.repo.load_record(stem)
        self.anatomical.set_locations(record.get("localizacao", []))

        self.regen_form_scene(0)

        fs.populate_from_dict(record)
        self.cam_scene.pu_entry.insert(0, record.get("pu", ""))
        self.cam_scene.pu_entry.config(state="disabled")

        # Restore ROI point data
        self.roi.roi_ferida    = record.get("roi da ferida", [])
        self.roi.roi_necrotico = record.get("roi tecido necrotico", [])
        self.roi.roi_background = record.get("roi tecido intacto", [])
        self.roi.roi_infetado  = record.get("roi infetado", [])
        self.roi.roi_sao       = record.get("roi tecido sao", [])

    # ==========================================================================
    # Frame update loop
    # ==========================================================================

    def update_image(self) -> None:
        """Grab a new frame and refresh the camera canvas. Scheduled at 15 ms."""
        pu_filled = bool(self.cam_scene.pu_entry.get())

        ok = self.camera.read_frame()
        if ok:
            changed = self.camera.tablet_colour.copy()
            snapshot = self.camera.distance_snapshot()
            distance_cm = self.camera.centre_depth_centimeters()
            if snapshot.is_valid or distance_cm > 0:
                distance_text = f"Distância: {distance_cm} cm"
            else:
                distance_text = "Distância: -- cm"
            self.cam_scene.set_distance_text(distance_text)

            distance_ok = False
            if self._check_distance:
                distance_ok = self.camera.is_at_capture_distance()
                if distance_ok:
                    cv2.rectangle(changed, (5, 5, 2545, 1435), (0, 255, 0), 5)
                cv2.rectangle(changed, (2480, 680), (2560, 760), 0)

                inter = Image.fromarray(
                    cv2.cvtColor(changed, cv2.COLOR_BGR2RGB)
                ).resize((1280, 720))
                pht = ImageTk.PhotoImage(inter)
                self.cam_scene.update_frame(pht, distance_ok, pu_filled)
            else:
                # Distance check disabled: allow capture regardless
                inter = Image.fromarray(
                    cv2.cvtColor(changed, cv2.COLOR_BGR2RGB)
                ).resize((1280, 720))
                pht = ImageTk.PhotoImage(inter)
                self.cam_scene.update_frame(pht, True, pu_filled)

        self.window.after(15, self.update_image)
