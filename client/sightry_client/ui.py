from __future__ import annotations

import io
import queue
import webbrowser
from datetime import datetime

import customtkinter as ctk
from PIL import Image

from .api import BackendClient
from .cache import TargetCache
from .config import ClientSettings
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
        self.after(200, lambda: self.node.start(settings.cameras))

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
            text="Dashboard",
            width=110,
            command=lambda: webbrowser.open(self.settings.dashboard_url),
        ).grid(row=0, column=2, padx=20, pady=12)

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
            f"Embedder: {self.settings.embedder.upper()}\n"
            f"Threshold: {self.settings.match_threshold:.2f}\n"
            f"Cooldown: {self.settings.cooldown_seconds}s\n"
            f"Store crops: {self.settings.store_crops}"
        )
        ctk.CTkLabel(sidebar, text=settings_text, justify="left", text_color="#cbd5e1").pack(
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
            elif event.kind == "thumbnail":
                self._update_thumbnail(str(event.payload["camera_id"]), event.payload["jpg"])
            elif event.kind == "camera_status":
                self._update_status_badge(
                    str(event.payload["camera_id"]), str(event.payload["status"])
                )
        self.after(100, self._drain_events)

    def _append_status(self, message: str) -> None:
        self.status.insert("1.0", f"{datetime.now().strftime('%H:%M:%S')}  {message}\n")

    def _append_match(self, payload: dict) -> None:
        line = (
            f"{datetime.now().strftime('%H:%M:%S')}  "
            f"{payload['camera_id']}  {payload['person_name']}  "
            f"{float(payload['score']):.3f}\n"
        )
        self.history.insert("1.0", line)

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
