class Figure:
    FIGURES = ["квадрат", "прямокутник", "трикутник"]

    def __init__(self, figure_type: str, length: int) -> None:
        assert length > 0, "Довжина має бути більшою за 0!"
        assert figure_type in self.FIGURES, "Невідомий тип фігури"
        self.type = figure_type
        self.length = length

    @property
    def get_figure_type(self) -> str:
        return self.type

    @property
    def get_figure_length(self) -> int:
        return self.length

    def get_angles(self) -> int:
        if self.type in ("квадрат", "прямокутник"):
            return 4
        if self.type == "трикутник":
            return 3
        raise ValueError("Невідомий тип фігури")


def validate_positive_number(value: int | float) -> int | float:
    if value <= 0:
        raise ValueError("Число має бути більшим за нуль!")
    return value


def count_vowels(text: str) -> int:
    vowels = set("aeiouаеєиіїоуюя")
    return sum(1 for char in text.lower() if char in vowels)


def get_user_number() -> int:
    raw = input("Введіть додатне число: ")
    number = int(raw)
    return validate_positive_number(number)
