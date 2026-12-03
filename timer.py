import time


class WorkTimer:
    def __init__(self):
        self.elapsed = 0.0
        self.started_at = None
        self.running = False

    def start(self):
        if not self.running:
            self.started_at = time.monotonic()
            self.running = True

    def pause(self):
        if self.running:
            self.elapsed += time.monotonic() - self.started_at
            self.started_at = None
            self.running = False

    def get_seconds(self):
        if self.running:
            return self.elapsed + (time.monotonic() - self.started_at)
        return self.elapsed

    def stop(self):
        self.pause()
        total = self.elapsed
        self.reset()
        return total

    def running_seconds(self):
        if not self.running:
            return 0.0
        return time.monotonic() - self.started_at

    def pause_for_inactivity(self, idle_seconds):
        previous_elapsed = self.elapsed
        self.pause()
        current_segment = self.elapsed - previous_elapsed
        deducted = min(current_segment, max(0.0, idle_seconds))
        self.elapsed -= deducted
        return deducted

    def restore_seconds(self, seconds):
        self.elapsed += max(0.0, seconds)

    def reset(self):
        self.elapsed = 0.0
        self.started_at = None
        self.running = False

    def get_formatted_time(self):
        seconds = int(self.get_seconds())
        hours, remainder = divmod(seconds, 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"
