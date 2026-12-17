# Звіт до роботи

## Тема: Загальне тестування та юніт-тести (Частина 1)

### Мета роботи:
Навчитися налаштовувати проєкт із Poetry та перевіряти коректність роботи програм у Python за допомогою `assert`, обробки винятків (`ValueError`), вбудованого модуля `unittest`, а також розширених можливостей `subTest` і `unittest.mock.patch`.

---

### Виконання роботи

Проєкт оформлено відповідно до вимог головної сторінки роботи:
* основні залежності (`flask`) та інструменти розробки (`pytest`, `pytest-cov`, `coverage`) розділено по групах у [`pyproject.toml`](./pyproject.toml) та зафіксовано у [`poetry.lock`](./poetry.lock);
* у [`pyproject.toml`](./pyproject.toml) додано конфігурацію `pytest` і `coverage`, а в корені проєкту створено [`Makefile`](./Makefile) для автоматизації запуску тестів;
* код та модульні тести розміщено у файлах [`app.py`](./app.py) і [`test.py`](./test.py).

Запуск тестів виконувався командами:

```bash
python test.py
python -m unittest -v
```

*(У середовищі Poetry: `poetry run python test.py`, `poetry run python -m unittest -v` або `make test`.)*

---

#### 1. Перевірка даних (валідація введеного числа)
* **Розробили/Створили:** Функцію `validate_positive_number(value)` у [`app.py`](./app.py), яка перевіряє, чи є число більшим за нуль, і викидає `ValueError` при некоректному значенні.
* **Програма вивела значення:**
  * Для коректного введення (`10`):
    ```text
    PS C:\lab07> python -c "from app import validate_positive_number; print(validate_positive_number(10))"
    10
    ```
  * Для некоректного введення (`-3`):
    ```text
    PS C:\lab07> python -c "from app import validate_positive_number; print(validate_positive_number(-3))"
    Traceback (most recent call last):
      File "<string>", line 1, in <module>
      File "C:\lab07\app.py", line 28, in validate_positive_number
        raise ValueError("Число має бути більшим за нуль!")
    ValueError: Число має бути більшим за нуль!
    ```
* **Отримано наступні результати:** Програма повертає валідне число без помилок і чітко сигналізує про некоректні дані через виняток `ValueError`, що також покрито юніт-тестами `test_validate_positive_number_valid` та `test_validate_positive_number_invalid`.
* **Навчились:** Розрізняти використання `assert` для внутрішніх перевірок і `raise ValueError` для валідації аргументів функцій.

---

#### 2. Тестування функцій (підрахунок голосних літер)
* **Розробили/Створили:** Функцію `count_vowels(text)` у [`app.py`](./app.py), яка підраховує голосні літери (як латинські `aeiou`, так і українські `аеєиіїоуюя`) незалежно від регістру, а також набір тестів у класі `TestValidationAndVowels` у [`test.py`](./test.py).
* **Програма вивела значення:** Усі тести (звичайні англійські рядки, рядок без голосних, порожній рядок `""`, рядки з цифрами `"12345"` та `"a1e2i3"`, рядки з українськими літерами `"Україна"` та `"Привіт"`) успішно пройшли перевірку.
* **Отримано наступні результати:** Покрито як базові сценарії (основне завдання), так і додаткові граничні випадки з порожнім рядком, цифрами та українською кирилицею.
* **Навчились:** Виділяти граничні випадки (edge cases) та організовувати модульні тести у класах, що наслідують `unittest.TestCase`.

---

#### 3. Перший приклад: клас `Figure`, перевірка помилки та нові тести
* **Розробили/Створили:**
  * Перевірили стартові файли `app.py` і `test.py` (тест довжини `test_figure_length` у стартовому прикладі вже був розкоментований і працював коректно).
  * Додали метод `get_angles()` до класу `Figure` для визначення кількості кутів (`4` для квадрата й прямокутника, `3` для трикутника).
  * Додали тести для `get_angles`, а також перевірки помилок для нульової довжини, від'ємної довжини (`-5`) і невідомого типу фігури (`"коло"`).
* **Демонстрація тесту, який спочатку не проходив, та результат після виправлення:**
  * *До виправлення* (тест `test_get_angles` запущено з помилковим значенням для трикутника — метод повертав `4` замість `3`):
    ```text
    test_get_angles (test.TestFigure) ... FAIL

    ======================================================================
    FAIL: test_get_angles (test.TestFigure)
    ----------------------------------------------------------------------
    Traceback (most recent call last):
      File "C:\lab07\test.py", line 32, in test_get_angles
        self.assertEqual(3, Figure("трикутник", 5).get_angles())
    AssertionError: 3 != 4

    ----------------------------------------------------------------------
    Ran 1 test in 0.000s

    FAILED (failures=1)
    ```
    ![Тест до виправлення](pictures/test_fail.png)

  * *Після виправлення* (у гілці `if self.type == "трикутник":` повертається коректне значення `3`):
    ```text
    test_get_angles (test.TestFigure) ... ok

    ----------------------------------------------------------------------
    Ran 1 test in 0.000s

    OK
    ```
    ![Тест після виправлення](pictures/test_pass.png)

* **Отримано наступні результати:** Усі тести для класу `Figure`, включно з перевірками винятків `AssertionError`, проходять успішно.
* **Навчились:** Використовувати `setUp()` для ініціалізації спільного об'єкта перед кожним тестом та `assertRaises()` для перевірки очікуваних помилок.

---

#### 4. Розширені можливості `unittest`: `subTest` та `unittest.mock.patch`
* **Розробили/Створили:**
  * Тест `test_all_figure_types_with_subtest` із використанням `self.subTest()` для перевірки всіх трьох типів `Figure` в одному тестовому методі.
  * Функцію `get_user_number()`, яка зчитує дані через `input()`, та два тести (`test_get_user_number_valid`, `test_get_user_number_invalid`) із декоратором `@patch("builtins.input", ...)`.
* **Пояснення призначення `subTest` та `mock` у власному прикладі:**

```text
<< Призначення subTest:
У методі test_all_figure_types_with_subtest контекстний менеджер self.subTest(figure_type=figure_type) дозволяє перевірити всі три типи фігур ("квадрат", "прямокутник", "трикутник") у циклі. На відміну від звичайного циклу, якщо один із наборів даних не пройде перевірку, виконання тесту не зупиниться на першій помилці, а у звіті буде точно вказано, для якої саме фігури виник збій.

Призначення mock (unittest.mock.patch):
Функція get_user_number() очікує ручного введення з клавіатури через вбудовану функцію input(). Декоратор @patch("builtins.input", return_value="10") підміняє input() на час виконання тесту, автоматично передаючи потрібне значення ("10" або "-5"). Це дозволяє запускати тести автоматично без участі користувача і додатково перевіряти факт виклику через mock_input.assert_called_once(). >>
```

---

#### Загальний результат виконання всіх тестів

```text
test_all_figure_types_with_subtest (test.TestFigure) ... ok
test_figure_length (test.TestFigure) ... ok
test_figure_type (test.TestFigure) ... ok
test_get_angles (test.TestFigure) ... ok
test_invalid_figure (test.TestFigure) ... ok
test_invalid_length (test.TestFigure) ... ok
test_negative_length (test.TestFigure) ... ok
test_get_user_number_invalid (test.TestUserInputMock) ... ok
test_get_user_number_valid (test.TestUserInputMock) ... ok
test_count_vowels_empty_string (test.TestValidationAndVowels) ... ok
test_count_vowels_english (test.TestValidationAndVowels) ... ok
test_count_vowels_no_vowels (test.TestValidationAndVowels) ... ok
test_count_vowels_ukrainian (test.TestValidationAndVowels) ... ok
test_count_vowels_with_digits (test.TestValidationAndVowels) ... ok
test_validate_positive_number_invalid (test.TestValidationAndVowels) ... ok
test_validate_positive_number_valid (test.TestValidationAndVowels) ... ok

----------------------------------------------------------------------
Ran 16 tests in 0.003s

OK
```

![Загальний результат виконання тестів](pictures/all_tests_ok.png)

---

### Висновок:

* **Що зроблено в роботі:** Налаштовано структуру проєкту (`pyproject.toml`, `poetry.lock`, `Makefile`, `.gitignore`) із розділенням основних і `dev`-залежностей, реалізовано валідацію введеного числа, функцію підрахунку голосних, метод `get_angles` для класу `Figure` та функцію з `input()`, а також написано та перевірено 16 модульних тестів за допомогою `unittest`, `subTest` і `unittest.mock.patch`.
* **Чи досягнуто мети роботи:** Так, мету роботи повністю досягнуто — усі 16 модульних тестів успішно реалізовані та проходять перевірку.
* **Які нові знання отримано:** Опановано структуру тестів у `unittest.TestCase`, життєвий цикл тестів (`setUp`), перевірку винятків (`assertRaises`), параметризацію перевірок через `subTest`, ізоляцію користувацького введення за допомогою `unittest.mock.patch`, а також конфігурацію проєкту через Poetry (`pyproject.toml`) і `Makefile`.
* **Чи вдалось відповісти на всі питання задані в ході роботи:** Так, надано відповіді на всі питання та окремо пояснено призначення `subTest` і `mock` на власних прикладах.
* **Чи вдалось виконати всі завдання:** Так, виконано всі основні (⭐) та додаткові (🔥) завдання першої частини роботи.
* **Чи виникли складності у виконанні завдання:** Невелике уточнення виникло зі стартовим прикладом `Figure`, де тест довжини вже був виправлений, тому демонстрацію стану «до/після виправлення» виконано на методі `get_angles`.
* **Чи подобається такий формат здачі роботи (Feedback):** Так, формат здачі через GitHub-репозиторій і Markdown-звіт зручний і наближений до реальної практики розробки.
* **Побажання для покращення (Suggestions):** Актуалізувати стартовий файл `example/testing/01_general_and_unittest/app.py` (або опис завдання), щоб збігалися очікувана помилка у тесті довжини та фактичний код прикладу.
