import pytest

from app import Figure


@pytest.mark.unit
@pytest.mark.parametrize(
    ("figure_type", "expected_angles"),
    [("квадрат", 4), ("прямокутник", 4), ("трикутник", 3)],
    ids=["square", "rectangle", "triangle"],
)
def test_get_angles(figure_type, expected_angles):
    assert Figure(figure_type, 1).get_angles == expected_angles


@pytest.mark.unit
def test_invalid_length():
    with pytest.raises(AssertionError):
        Figure("квадрат", 0)


@pytest.mark.unit
def test_invalid_type():
    with pytest.raises(AssertionError):
        Figure("коло", 1)


def test_unknown_type_uses_fallback():
    figure = Figure("квадрат", 1)
    figure.type = "коло"

    assert figure.get_angles == 0
