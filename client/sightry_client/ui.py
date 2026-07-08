from __future__ import annotations

import io
import queue
import webbrowser
from datetime import datetime

import customtkinter as ctk
from PIL import Image

from .api import BackendClient
from .cache import TargetCache
from .camera import CameraConfigWatcher
from .config import ClientRuntimeSettings, ClientSettings
from .inference import LocalInferenceEngine
from .matching import DebouncedAlertGate, MatchEngine
from .node import SurveillanceNode, UiEvent
from .privacy import PrivacyFilter


class SightryDashboard(ctk.CTk):
    def __init__(self, settings: ClientSettings) -> None:
        super().__init__()
        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.settings = settings
        self.title("Sightry Node")
        self.geometry("1220x760")
        self.protocol("WM_DELETE_WINDOW", self._on_close)
        self.events: queue.Queue[UiEvent] = queue.Queue()
        self.thumbnail_labels: dict[str, ctk.CTkLabel] = {}
        self.status_badges: dict[str, ctk.CTkLabel] = {}
        self.runtime_settings = ClientRuntimeSettings(
            threshold=settings.match_threshold,
            cooldown_seconds=settings.cooldown_seconds,
            store_crops=settings.store_crops,
            embedder_mode=settings.embedder,
        )
        self.camera_watcher = CameraConfigWatcher(settings.camera_config_path, self._reload_cameras)

        self.node = SurveillanceNode(
            backend=BackendClient(settings.backend_url),
            cache=TargetCache(settings.cache_path),
            matcher=MatchEngine(settings.match_threshold),
            inference=LocalInferenceEngine(),
            privacy=PrivacyFilter(),
            node_id=settings.node_id,
            alert_gate=DebouncedAlertGate(cooldown_seconds=settings.cooldown_seconds),
            emit=self.events.put,
        )

        self._build_layout()
        self.after(100, self._drain_events)
        self.after(200, self._start_all)
        self.after(1000, self._poll_camera_config)

    def _build_layout(self) -> None:
        self.grid_columnconfigure(0, weight=1)
        self.grid_columnconfigure(1, weight=0)
        self.grid_rowconfigure(1, weight=1)

        header = ctk.CTkFrame(self, corner_radius=0, fg_color="#0d1622")
        header.grid(row=0, column=0, columnspan=2, sticky="ew")
        header.grid_columnconfigure(1, weight=1)
        ctk.CTkLabel(header, text="Sightry Node", font=("Segoe UI", 22, "bold")).grid(
            row=0, column=0, padx=20, pady=16, sticky="w"
        )
        ctk.CTkLabel(header, text=self.settings.node_id, text_color="#9ca3af").grid(
            row=0, column=1, padx=20, pady=16, sticky="e"
        )
        ctk.CTkButton(
            header,
            text="Start All",
            width=96,
            command=self._start_all,
        ).grid(row=0, column=2, padx=(10, 4), pady=12)
        ctk.CTkButton(
            header,
            text="Stop All",
            width=96,
            command=self._stop_all,
        ).grid(row=0, column=3, padx=4, pady=12)
        ctk.CTkButton(
            header,
            text="Dashboard",
            width=110,
            command=lambda: webbrowser.open(self.settings.dashboard_url),
        ).grid(row=0, column=4, padx=20, pady=12)

        self.feed_frame = ctk.CTkFrame(self, corner_radius=0, fg_color="#071018")
        self.feed_frame.grid(row=1, column=0, sticky="nsew")
        self.feed_frame.grid_columnconfigure((0, 1), weight=1)

        for index, camera in enumerate(self.settings.cameras):
            card = ctk.CTkFrame(self.feed_frame, fg_color="#0d1622", corner_radius=8)
            card.grid(row=index // 2, column=index % 2, padx=14, pady=14, sticky="nsew")
            card.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(card, text=camera.name, text_color="#e5edf6").grid(
                row=0, column=0, padx=12, pady=(10, 4), sticky="w"
            )
            badge = ctk.CTkLabel(
                card,
                text="DISABLED",
                text_color="#f8fafc",
                fg_color="#334155",
                corner_radius=5,
            )
            badge.grid(row=0, column=1, padx=12, pady=(10, 4), sticky="e")
            label = ctk.CTkLabel(
                card, text="Waiting for frames", width=320, height=180, fg_color="#020617"
            )
            label.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=12, pady=(0, 12))
            self.thumbnail_labels[camera.camera_id] = label
            self.status_badges[camera.camera_id] = badge

        sidebar = ctk.CTkFrame(self, corner_radius=0, fg_color="#0d1622", width=360)
        sidebar.grid(row=1, column=1, sticky="ns")
        sidebar.grid_propagate(False)
        ctk.CTkLabel(sidebar, text="Last Matches", font=("Segoe UI", 18, "bold")).pack(
            anchor="w", padx=16, pady=(18, 8)
        )
        self.history = ctk.CTkTextbox(sidebar, height=280, fg_color="#020617", text_color="#f9fafb")
        self.history.pack(fill="both", expand=True, padx=16, pady=(0, 16))
        settings_text = (
            f"Embedder: {self.runtime_settings.embedder_label}\n"
            f"Cooldown: {self.runtime_settings.cooldown_seconds}s"
        )
        ctk.CTkLabel(sidebar, text=settings_text, justify="left", text_color="#cbd5e1").pack(
            anchor="w", padx=16, pady=(0, 16)
        )
        ctk.CTkLabel(sidebar, text="Threshold", text_color="#cbd5e1").pack(
            anchor="w", padx=16, pady=(0, 4)
        )
        self.threshold_slider = ctk.CTkSlider(
            sidebar,
            from_=0.3,
            to=0.7,
            number_of_steps=40,
            command=self._set_threshold,
        )
        self.threshold_slider.set(self.runtime_settings.threshold)
        self.threshold_slider.pack(fill="x", padx=16, pady=(0, 12))
        self.crop_switch = ctk.CTkSwitch(
            sidebar,
            text="Store alert crops",
            command=self._toggle_store_crops,
        )
        if self.runtime_settings.store_crops:
            self.crop_switch.select()
        self.crop_switch.pack(anchor="w", padx=16, pady=(0, 16))
        ctk.CTkLabel(sidebar, text="Cooldown seconds", text_color="#cbd5e1").pack(
            anchor="w", padx=16, pady=(0, 4)
        )
        self.cooldown_entry = ctk.CTkEntry(sidebar)
        self.cooldown_entry.insert(0, str(self.runtime_settings.cooldown_seconds))
        self.cooldown_entry.pack(fill="x", padx=16, pady=(0, 8))
        ctk.CTkButton(sidebar, text="Apply Cooldown", command=self._set_cooldown).pack(
            anchor="w", padx=16, pady=(0, 16)
        )
        ctk.CTkLabel(sidebar, text="Status", font=("Segoe UI", 18, "bold")).pack(
            anchor="w", padx=16, pady=(0, 8)
        )
        self.status = ctk.CTkTextbox(sidebar, height=210, fg_color="#020617", text_color="#d1d5db")
        self.status.pack(fill="x", padx=16, pady=(0, 16))

    def _drain_events(self) -> None:
        while True:
            try:
                event = self.events.get_nowait()
            except queue.Empty:
                break
            if event.kind == "status":
                self._append_status(str(event.payload["message"]))
            elif event.kind == "match":
                self._append_match(event.payload)
                self._show_match_popup(event.payload)
            elif event.kind == "thumbnail":
                self._update_thumbnail(str(event.payload["camera_id"]), event.payload["jpg"])
            elif event.kind == "camera_status":
                self._update_status_badge(
                    str(event.payload["camera_id"]), str(event.payload["status"])
                )
        self.after(100, self._drain_events)

    def _start_all(self) -> None:
        if not self.node.running:
            self.node.start(self.settings.cameras)

    def _stop_all(self) -> None:
        self.node.stop()

    def _reload_cameras(self, cameras) -> None:
        self.settings = self.settings.__class__(**{**self.settings.__dict__, "cameras": cameras})
        self.node.reload_cameras(cameras)

    def _poll_camera_config(self) -> None:
        self.camera_watcher.poll()
        self.after(1000, self._poll_camera_config)

    def _append_status(self, message: str) -> None:
        self.status.insert("1.0", f"{datetime.now().strftime('%H:%M:%S')}  {message}\n")

    def _append_match(self, payload: dict) -> None:
        line = (
            f"{datetime.now().strftime('%H:%M:%S')}  "
            f"{payload['camera_id']}  {payload['person_name']}  "
            f"{float(payload['score']):.3f}\n"
        )
        self.history.insert("1.0", line)

    def _set_threshold(self, value: float) -> None:
        self.runtime_settings = self.runtime_settings.with_threshold(float(value))
        self.node.matcher.threshold = self.runtime_settings.threshold

    def _toggle_store_crops(self) -> None:
        self.runtime_settings = self.runtime_settings.with_store_crops(bool(self.crop_switch.get()))

    def _set_cooldown(self) -> None:
        try:
            seconds = int(self.cooldown_entry.get())
        except ValueError:
            seconds = self.runtime_settings.cooldown_seconds
        self.runtime_settings = self.runtime_settings.with_cooldown(seconds)
        self.node.alert_gate.cooldown_seconds = self.runtime_settings.cooldown_seconds
        self.cooldown_entry.delete(0, "end")
        self.cooldown_entry.insert(0, str(self.runtime_settings.cooldown_seconds))

    def _show_match_popup(self, payload: dict) -> None:
        jpg = payload.get("thumbnail_jpg")
        if not isinstance(jpg, bytes):
            return
        popup = ctk.CTkToplevel(self)
        popup.title("Sightry Match")
        popup.geometry("360x280")
        image = Image.open(io.BytesIO(jpg))
        ctk_image = ctk.CTkImage(light_image=image, dark_image=image, size=(220, 220))
        label = ctk.CTkLabel(
            popup,
            image=ctk_image,
            text=f"{payload.get('person_name', 'Match')} on {payload.get('camera_id', '')}",
            compound="top",
        )
        label.image = ctk_image
        label.pack(fill="both", expand=True, padx=16, pady=16)

    def _update_thumbnail(self, camera_id: str, jpg: object) -> None:
        if not isinstance(jpg, bytes) or camera_id not in self.thumbnail_labels:
            return
        image = Image.open(io.BytesIO(jpg))
        ctk_image = ctk.CTkImage(light_image=image, dark_image=image, size=(320, 180))
        label = self.thumbnail_labels[camera_id]
        label.configure(image=ctk_image, text="")
        label.image = ctk_image

    def _update_status_badge(self, camera_id: str, status: str) -> None:
        badge = self.status_badges.get(camera_id)
        if badge is not None:
            badge.configure(text=status)

    def _on_close(self) -> None:
        self.node.stop()
        self.destroy()


def run_dashboard(settings: ClientSettings) -> None:
    settings.cache_path.parent.mkdir(parents=True, exist_ok=True)
    app = SightryDashboard(settings)
    app.mainloop()
