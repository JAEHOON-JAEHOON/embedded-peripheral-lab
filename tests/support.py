"""A recording transport for protocol-level tests."""


class RecordingTransport:
    def __init__(self, reply: bytes):
        self.reply = reply
        self.calls = []

    def exchange(self, tx: bytes, *, mode: int, speed_hz: int) -> bytes:
        self.calls.append((tx, mode, speed_hz))
        return self.reply
