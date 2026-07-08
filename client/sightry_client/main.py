from __future__ import annotations

import argparse

from .config import ClientSettings
from .ui import run_dashboard


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Run a Sightry desktop node.")
    parser.add_argument(
        "--camera",
        action="append",
        dest="cameras",
        help=(
            "Camera source: RTSP URL, webcam:0, file path, "
            "mock:file:C:/path/video.mp4, or mock:synthetic."
        ),
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    settings = ClientSettings.from_env(cameras=args.cameras)
    run_dashboard(settings)


if __name__ == "__main__":
    main()
