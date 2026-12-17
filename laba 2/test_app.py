import pytest

from app import Figure


@pytest.mark.unit
def test_triangle_type():
    assert Figure("трикутник", 4).type == "трикутник"


@pytest.mark.unit
def test_square_length(square):
    assert square.get_figure_length == 5


@pytest.mark.parametrize(
    "figure_type",
    Figure.FIGURES,
    ids=["square", "rectangle", "triangle"],
)
def test_allowed_figure(figure_type):
    figure = Figure(figure_type, 1)
    assert figure.type == figure_type
    assert figure.get_figure_length == 1


def test_figure_length_10(figure_length_10):
    assert figure_length_10.type == "прямокутник"
    assert figure_length_10.get_figure_length == 10


def test_invalid_figure():
    with pytest.raises(AssertionError):
        Figure("коло", 1)


@pytest.mark.parametrize(
    "invalid_type",
    ["коло", "ромб", "трапеція", ""],
    ids=["circle", "rhombus", "trapezoid", "empty"],
)
def test_invalid_figure_types(invalid_type):
    with pytest.raises(AssertionError, match="Невідомий тип фігури"):
        Figure(invalid_type, 1)


@pytest.mark.parametrize("invalid_length", [0, -1, -10])
def test_invalid_figure_lengths(invalid_length):
    with pytest.raises(AssertionError, match="Довжина має бути більшою за 0!"):
        Figure("квадрат", invalid_length)


def test_allowed_figures_count(allowed_figures):
    assert len(allowed_figures) == 3
    assert "трикутник" in allowed_figures


def test_allowed_figures_creation(allowed_figures):
    for figure_type in allowed_figures:
        assert Figure(figure_type, 2).type == figure_type
