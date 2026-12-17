import pytest

from app import Figure


@pytest.fixture
def square() -> Figure:
    return Figure("квадрат", 5)


@pytest.fixture
def figure_length_10() -> Figure:
    return Figure("прямокутник", 10)


@pytest.fixture(scope="module")
def allowed_figures() -> list[str]:
    return Figure.FIGURES
