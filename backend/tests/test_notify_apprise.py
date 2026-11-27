from __future__ import annotations

from sightry_backend.contracts import AppriseTarget, SightingEvent
from sightry_backend.notify.apprise_sender import AppriseSender, format_message


def _event(crop_path: str | None = None) -> SightingEvent:
    return SightingEvent(
        sighting_id="s1",
        person_id="p1",
        person_name="Ada",
        camera_id="front_door",
        score=0.8634,
        timestamp="2026-11-28T08:24:00+00:00",
        crop_path=crop_path,
    )


class _FakeApprise:
    def __init__(self, result: bool = True) -> None:
        self.urls: list[str] = []
        self.calls: list[dict] = []
        self.result = result

    def add(self, url: str) -> None:
        self.urls.append(url)

    def notify(self, title: str, body: str, attach: str | None = None) -> bool:
        self.calls.append({"title": title, "body": body, "attach": attach})
        return self.result


def test_format_message_is_text_only():
    assert format_message(_event()) == ("Sightry", "Ada seen at front_door · score 0.86")


def test_send_adds_the_url_and_notifies_without_attachment_by_default(tmp_path):
    crop = tmp_path / "c.jpg"
    crop.write_bytes(b"x")
    fake = _FakeApprise()
    sender = AppriseSender(AppriseTarget(name="phone", url="ntfy://h/t"), factory=lambda: fake)
    assert sender.send(_event(str(crop))) is True
    assert fake.urls == ["ntfy://h/t"]
    assert fake.calls[0]["attach"] is None


def test_send_attaches_the_crop_when_opted_in(tmp_path):
    crop = tmp_path / "c.jpg"
    crop.write_bytes(b"x")
    fake = _FakeApprise()
    target = AppriseTarget(name="phone", url="ntfy://h/t", attach_thumbnail=True)
    AppriseSender(target, factory=lambda: fake).send(_event(str(crop)))
    assert fake.calls[0]["attach"] == str(crop)


def test_send_returns_false_when_apprise_fails_or_raises():
    target = AppriseTarget(name="phone", url="ntfy://h/t")
    assert AppriseSender(target, factory=lambda: _FakeApprise(result=False)).send(_event()) is False

    def boom():
        raise RuntimeError("no apprise")

    assert AppriseSender(target, factory=boom).send(_event()) is False
