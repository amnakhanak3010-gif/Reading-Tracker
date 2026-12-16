
from abc import ABC, abstractmethod


# Parent Abstract Class
class ReadingGoal(ABC):

    def __init__(self, target, period):
        if isinstance(target, bool) or not isinstance(target, int):
            raise TypeError("Goal target must be a whole number.")

        if target <= 0:
            raise ValueError("Goal target must be greater than zero.")

        if not isinstance(period, str) or not period.strip():
            raise ValueError("Period must be a valid string.")

        self.target = target
        self.period = period.strip()

    @abstractmethod
    def calculate_progress(self, completed):
        pass

    def is_achieved(self, completed):
        self._validate_completed(completed)
        return completed >= self.target

    def _validate_completed(self, completed):
        if isinstance(completed, bool) or not isinstance(completed, int):
            raise TypeError("Completed amount must be a whole number.")

        if completed < 0:
            raise ValueError("Completed amount cannot be negative.")

    def __str__(self):
        return f"{self.period} Reading Goal: {self.target}"


# Child Class 1
class MonthlyBookGoal(ReadingGoal):

    def __init__(self, target, period="Monthly"):
        super().__init__(target, period)

    def calculate_progress(self, completed):
        self._validate_completed(completed)
        return min((completed / self.target) * 100, 100)


# Child Class 2
class PageReadingGoal(ReadingGoal):

    def __init__(self, target, period="Monthly"):
        super().__init__(target, period)

    def calculate_progress(self, completed):
        self._validate_completed(completed)
        return min((completed / self.target) * 100, 100)
