import unittest
from unittest.mock import patch

from app import Figure, count_vowels, get_user_number, validate_positive_number


class TestFigure(unittest.TestCase):
    def setUp(self) -> None:
        self.obj = Figure("квадрат", 5)

    def test_figure_type(self):
        self.assertEqual("квадрат", self.obj.get_figure_type)

    def test_figure_length(self):
        self.assertEqual(5, self.obj.get_figure_length)

    def test_invalid_figure(self):
        with self.assertRaises(AssertionError):
            Figure("коло", 1)

    def test_invalid_length(self):
        with self.assertRaises(AssertionError):
            Figure("квадрат", 0)

    def test_negative_length(self):
        with self.assertRaises(AssertionError):
            Figure("квадрат", -5)

    def test_get_angles(self):
        self.assertEqual(4, Figure("квадрат", 5).get_angles())
        self.assertEqual(4, Figure("прямокутник", 5).get_angles())
        self.assertEqual(3, Figure("трикутник", 5).get_angles())

    def test_all_figure_types_with_subtest(self):
        expected_angles = {
            "квадрат": 4,
            "прямокутник": 4,
            "трикутник": 3,
        }
        for figure_type, angles in expected_angles.items():
            with self.subTest(figure_type=figure_type):
                fig = Figure(figure_type, 5)
                self.assertEqual(figure_type, fig.get_figure_type)
                self.assertEqual(angles, fig.get_angles())


class TestValidationAndVowels(unittest.TestCase):
    def test_validate_positive_number_valid(self):
        self.assertEqual(10, validate_positive_number(10))

    def test_validate_positive_number_invalid(self):
        with self.assertRaises(ValueError):
            validate_positive_number(0)
        with self.assertRaises(ValueError):
            validate_positive_number(-3)

    def test_count_vowels_english(self):
        self.assertEqual(2, count_vowels("hello"))
        self.assertEqual(2, count_vowels("APPLE"))

    def test_count_vowels_no_vowels(self):
        self.assertEqual(0, count_vowels("bcdfg"))

    def test_count_vowels_empty_string(self):
        self.assertEqual(0, count_vowels(""))

    def test_count_vowels_with_digits(self):
        self.assertEqual(0, count_vowels("12345"))
        self.assertEqual(3, count_vowels("a1e2i3"))

    def test_count_vowels_ukrainian(self):
        self.assertEqual(4, count_vowels("Україна"))
        self.assertEqual(2, count_vowels("Привіт"))


class TestUserInputMock(unittest.TestCase):
    @patch("builtins.input", return_value="10")
    def test_get_user_number_valid(self, mock_input):
        self.assertEqual(10, get_user_number())
        mock_input.assert_called_once()

    @patch("builtins.input", return_value="-5")
    def test_get_user_number_invalid(self, mock_input):
        with self.assertRaises(ValueError):
            get_user_number()
        mock_input.assert_called_once()


if __name__ == "__main__":
    unittest.main(verbosity=2)
