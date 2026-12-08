### StrUvA, a Strava alternative
### part of the ECPC assignment "eindfeest"
### Lucas van den Born & Noah Zeeman - Universiteit van Amsterdam

# THIS CODE HAS BEEN WRITTEN ENTIRELY BY CLAUDE

from PySide6.QtCore import QElapsedTimer, QTimer, Qt
from PySide6.QtWidgets import QLabel


class Stopwatch(QLabel):
    """A label that works as a stopwatch, shown as HH:MM:SS.mmm"""

    def __init__(self, parent=None):
        super().__init__(parent)

        # measures the time since the last start or resume
        self._clock = QElapsedTimer()
        # time collected before the last pause, in milliseconds
        self._banked_ms = 0
        self._running = False

        # only refreshes the display, it does not measure the time
        self._refresh_timer = QTimer(self)
        self._refresh_timer.setInterval(10)
        self._refresh_timer.timeout.connect(self._update_display)

        self.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = self.font()
        font.setPointSize(24)
        self.setFont(font)

        self._update_display()

    def is_running(self):
        """Returns True if the stopwatch is counting"""
        return self._running

    def elapsed_ms(self):
        """Returns the total measured time in milliseconds"""
        if self._running:
            return self._banked_ms + self._clock.elapsed()
        return self._banked_ms

    def start(self):
        """Starts the stopwatch, or resumes it after a pause"""
        if self._running:
            return
        self._clock.start()
        self._running = True
        self._refresh_timer.start()

    def pause(self):
        """Pauses the stopwatch and keeps the measured time"""
        if not self._running:
            return
        self._banked_ms += self._clock.elapsed()
        self._running = False
        self._refresh_timer.stop()
        self._update_display()

    def reset(self):
        """Stops the stopwatch and sets it back to zero"""
        self._refresh_timer.stop()
        self._running = False
        self._banked_ms = 0
        self._update_display()

    def _update_display(self):
        seconds, milliseconds = divmod(self.elapsed_ms(), 1000)
        minutes, seconds = divmod(seconds, 60)
        hours, minutes = divmod(minutes, 60)
        self.setText(f"{hours:02d}:{minutes:02d}:{seconds:02d}.{milliseconds:03d}")