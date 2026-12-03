class CreditBank:
    def __init__(self):
        self.work_seconds = 0
        self.ratio = 3

    def add_work(self, seconds):
        if seconds < 0:
            raise ValueError("Le temps de travail ne peut pas être négatif.")
        self.work_seconds += int(seconds)

    def get_work_seconds(self):
        return self.work_seconds

    def get_available_seconds(self):
        return self.work_seconds // self.ratio

    @staticmethod
    def format_duration(seconds):
        hours, remainder = divmod(int(seconds), 3600)
        minutes, seconds = divmod(remainder, 60)
        return f"{hours:02d}:{minutes:02d}:{seconds:02d}"

    def get_formatted_balance(self):
        return self.format_duration(self.get_available_seconds())

    def get_formatted_work(self):
        return self.format_duration(self.get_work_seconds())
