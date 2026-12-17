# Звіт до роботи

## Тема: Тестування з бібліотекою pytest (Частина 2)

### Мета роботи:
Опанувати основи тестування в Python за допомогою сторонньої бібліотеки `pytest`: написання лаконічних тестових функцій із `assert` та `pytest.raises`, використання параметризації (`@pytest.mark.parametrize`), спільних `fixtures` у `conftest.py` (зокрема зі `scope="module"`), власних маркерів (`@pytest.mark.unit`) і параметрів діагностики (`-v`, `-m`, `-x`, `--tb=short`).

---

### Виконання роботи

#### 1. Встановлення `pytest` та структура проєкту
Бібліотеку `pytest` додано як залежність для розробки (група `dev`) через Poetry:

```bash
poetry add --group dev pytest
# або через pip у віртуальному середовищі:
pip install pytest
```

Структура проєкту:
* [`app.py`](./app.py) — клас `Figure` (дозволені фігури: `"квадрат"`, `"прямокутник"`, `"трикутник"`, перевірка типу та довжини через `assert`);
* [`conftest.py`](./conftest.py) — спільні `fixtures` (`square`, `figure_length_10`, `allowed_figures` зі `scope="module"`);
* [`test_app.py`](./test_app.py) — 16 тестових кейсів у стилі `pytest`;
* [`pyproject.toml`](./pyproject.toml) та [`poetry.lock`](./poetry.lock) — залежності проєкту й реєстрація власних маркерів у секції `[tool.pytest.ini_options]`;
* [`Makefile`](./Makefile) — команди для запуску тестів (`make test`, `make unit`).

---

#### 2. Різниця між тестом `unittest.TestCase` та функцією `pytest`

| Характеристика | `unittest.TestCase` | Функція `pytest` |
| :--- | :--- | :--- |
| **Структура** | Потрібно створювати клас-нащадок `unittest.TestCase` і методи `test_*`. | Достатньо звичайної функції `def test_*():` без класів і зайвого коду. |
| **Перевірки** | Спеціальні методи `self.assertEqual()`, `self.assertTrue()`, `self.assertRaises()`. | Стандартний оператор Python `assert` (із детальною розшифровкою значень при падінні) та `with pytest.raises(...)`. |
| **Підготовка даних** | Методи `setUp()` / `tearDown()` на рівні класу. | Гнучкі `fixtures` (`@pytest.fixture`) із налаштуванням області дії (`scope`) та спільним файлом `conftest.py`. |
| **Параметризація** | Цикл із `with self.subTest(...)` усередині одного методу. | Декоратор `@pytest.mark.parametrize`, який створює окремий тестовий випадок для кожного набору даних. |
| **Вибірковий запуск** | Запуск окремого класу або методу за повним шляхом. | Фільтрація за маркерами (`pytest -m unit`), ключовими словами (`-k`) або шляхом `test_app.py::test_triangle_type`. |

---

#### 3. Параметризація, `fixtures` та маркери (приклади реалізації)

* **Спільні `fixtures` у [`conftest.py`](./conftest.py)** (зокрема `figure_length_10` для фігури довжиною `10` та `allowed_figures` зі `scope="module"`):
  ```python
  @pytest.fixture
  def figure_length_10() -> Figure:
      return Figure("прямокутник", 10)


  @pytest.fixture(scope="module")
  def allowed_figures() -> list[str]:
      return Figure.FIGURES
  ```

* **Параметризація дозволених фігур та некоректних вхідних даних у [`test_app.py`](./test_app.py):**
  ```python
  @pytest.mark.parametrize(
      "figure_type",
      Figure.FIGURES,
      ids=["square", "rectangle", "triangle"],
  )
  def test_allowed_figure(figure_type):
      figure = Figure(figure_type, 1)
      assert figure.type == figure_type
      assert figure.get_figure_length == 1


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
  ```

* **Використання `fixture` зі `scope="module"` у двох тестах:**
  `allowed_figures` створюється один раз на весь модуль `test_app.py` та передається аргументом у `test_allowed_figures_count` і `test_allowed_figures_creation`.

* **Власний маркер `@pytest.mark.unit`:**
  Маркер `unit` зареєстровано в [`pyproject.toml`](./pyproject.toml) у секції `[tool.pytest.ini_options]` і додано до двох тестів (`test_triangle_type` та `test_square_length`):
  ```python
  @pytest.mark.unit
  def test_triangle_type():
      assert Figure("трикутник", 4).type == "трикутник"


  @pytest.mark.unit
  def test_square_length(square):
      assert square.get_figure_length == 5
  ```

---

#### 4. Запуск усіх тестів (`pytest -v`)

```text
(.venv) PS C:\lab07_pytest> pytest -v
=========================================== test session starts ============================================
platform win32 -- Python 3.12.7, pytest-9.2.0, pluggy-1.7.0 -- C:\lab07_pytest\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\lab07_pytest
configfile: pyproject.toml
testpaths: .
plugins: cov-7.1.0
collected 16 items

test_app.py::test_triangle_type PASSED                                                                [  6%]
test_app.py::test_square_length PASSED                                                                [ 12%]
test_app.py::test_allowed_figure[square] PASSED                                                       [ 18%]
test_app.py::test_allowed_figure[rectangle] PASSED                                                    [ 25%]
test_app.py::test_allowed_figure[triangle] PASSED                                                     [ 31%]
test_app.py::test_figure_length_10 PASSED                                                             [ 37%]
test_app.py::test_invalid_figure PASSED                                                               [ 43%]
test_app.py::test_invalid_figure_types[circle] PASSED                                                 [ 50%]
test_app.py::test_invalid_figure_types[rhombus] PASSED                                                [ 56%]
test_app.py::test_invalid_figure_types[trapezoid] PASSED                                              [ 62%]
test_app.py::test_invalid_figure_types[empty] PASSED                                                  [ 68%]
test_app.py::test_invalid_figure_lengths[0] PASSED                                                    [ 75%]
test_app.py::test_invalid_figure_lengths[-1] PASSED                                                   [ 81%]
test_app.py::test_invalid_figure_lengths[-10] PASSED                                                  [ 87%]
test_app.py::test_allowed_figures_count PASSED                                                        [ 93%]
test_app.py::test_allowed_figures_creation PASSED                                                     [100%]

============================================ 16 passed in 0.04s ============================================
```

![Результат запуску pytest -v](pictures/pytest_all_v.png)

---

#### 5. Запуск лише тестів із маркером `unit` (`pytest -m unit -v`)

```text
(.venv) PS C:\lab07_pytest> pytest -m unit -v
=========================================== test session starts ============================================
platform win32 -- Python 3.12.7, pytest-9.2.0, pluggy-1.7.0 -- C:\lab07_pytest\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\lab07_pytest
configfile: pyproject.toml
testpaths: .
plugins: cov-7.1.0
collected 16 items / 14 deselected / 2 selected

test_app.py::test_triangle_type PASSED                                                                [ 50%]
test_app.py::test_square_length PASSED                                                                [100%]

===================================== 2 passed, 14 deselected in 0.02s =====================================
```

![Результат запуску pytest -m unit -v](pictures/pytest_unit_v.png)

Як видно з виводу (`collected 16 items / 14 deselected / 2 selected`), `pytest` відібрав і виконав лише два тести з декоратором `@pytest.mark.unit`, пропустивши решту 14.

---

#### 6. Діагностика помилки: навмисно зламаний тест і `pytest -x --tb=short`

Для перевірки діагностичних опцій у `test_triangle_type` (рядок 8 у `test_app.py`) очікуваний тип тимчасово змінено на `"квадрат"` і запущено `pytest -x --tb=short`:

```text
(.venv) PS C:\lab07_pytest> pytest -x --tb=short
=========================================== test session starts ============================================
platform win32 -- Python 3.12.7, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\lab07_pytest
configfile: pyproject.toml
testpaths: .
plugins: cov-7.1.0
collected 16 items

test_app.py F                                                                                         [  6%]

================================================= FAILURES =================================================
____________________________________________ test_triangle_type ____________________________________________
test_app.py:8: in test_triangle_type
    assert Figure("трикутник", 4).type == "квадрат"
E   AssertionError: assert 'трикутник' == 'квадрат'
E     
E     - квадрат
E     + трикутник
========================================= short test summary info ==========================================
FAILED test_app.py::test_triangle_type - AssertionError: assert 'трикутник' == 'квадрат'
!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!! stopping after 1 failures !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
============================================ 1 failed in 0.05s =============================================
```

![Результат запуску pytest -x --tb=short](pictures/pytest_fail_x_short.png)

**Пояснення результату:**
* Прапорець **`-x`** (`--exitfirst`) зупинив виконання на першому ж невдалому тесті (`stopping after 1 failures` на 6% прогресу), не витрачаючи час на запуск решти 15 тестів.
* Прапорець **`--tb=short`** вивів компактний traceback: точне місце збою (`test_app.py:8: in test_triangle_type`), рядок коду з `assert` та наочне порівняння фактичного й очікуваного значень (`- квадрат` / `+ трикутник`).
* Після перевірки тест повернуто до коректного стану — у фінальному файлі [`test_app.py`](./test_app.py) усі 16 тестів проходять успішно.

---

### Висновок:

* **Що зроблено в роботі:** Налаштовано тестування проєкту з `pytest`, винесено спільні `fixtures` у `conftest.py` (включно з фігурою довжиною 10 та `allowed_figures` зі `scope="module"`), реалізовано параметризовані тести для всіх дозволених фігур, некоректних типів і некоректних значень довжини, додано та перевірено маркер `unit`, а також протестовано діагностику помилок через `pytest -x --tb=short`.
* **Чи досягнуто мети роботи:** Так, мету роботи досягнуто — усі 16 тестових кейсів у `test_app.py` успішно проходять перевірку, а вибірковий запуск за маркером і діагностика падіння працюють коректно.
* **Які нові знання отримано:** Опановано роботу з `pytest`, `pytest.raises`, `@pytest.mark.parametrize`, `fixtures` різних областей дії (`function`, `module`), `conftest.py`, реєстрацію власних маркерів у `pyproject.toml` та ключі запуску `-v`, `-m`, `-x`, `--tb=short`.
* **Чи вдалось відповісти на всі питання задані в ході роботи:** Так, порівняно `unittest.TestCase` із функціями `pytest`, пояснено призначення `-x` та `--tb=short` і наведено приклади параметризації, `fixtures` і маркерів.
* **Чи вдалось виконати всі завдання:** Так, виконано всі обов'язкові (⭐) та додаткові (🔥) завдання другої частини роботи.
* **Чи виникли складності у виконанні завдання:** Особливих складнощів не виникло; окрему увагу приділили реєстрації маркера `unit` у `pyproject.toml`, щоб `pytest` не видавав попереджень про невідомий маркер, а також додали `ids` до параметризації для читабельного виводу кириличних параметрів у терміналі.
* **Чи подобається такий формат здачі роботи (Feedback):** Так, формат зручний, а тести на `pytest` виявилися помітно коротшими й зручнішими для читання, ніж у `unittest`.
* **Побажання для покращення (Suggestions):** Додати у приклади коротку згадку про параметр `ids` у `@pytest.mark.parametrize`, оскільки за замовчуванням `pytest` екранує кирилицю у виводі `-v` як unicode-послідовності.
