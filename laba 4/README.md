# Звіт до роботи

## Тема: Інтеграційне тестування (Частина 4: Flask, SQLite та JSON)

### Мета роботи:
Навчитися писати інтеграційні тести для вебзастосунку на Flask, перевіряючи повну взаємодію компонентів — HTTP-маршрутів, бізнес-логіки, бази даних SQLite та файлової системи (експорту у JSON) — без заміни реальних ресурсів mock-об'єктами, використовуючи ізольовану тимчасову папку `tmp_path`.

---

### Виконання роботи

#### 1. Встановлення залежностей та запуск тестів
Залежності (`flask` в основній групі та `pytest` у групі розробки `dev`) налаштовано через Poetry:

```bash
poetry add flask
poetry add --group dev pytest
# або за прикладом завдання:
poetry add --group dev flask pytest
# або через pip у віртуальному середовищі:
pip install flask pytest
```

Команди для запуску тестів:

```bash
pytest -v
pytest test_app.py::test_create_task
# або через Poetry / Makefile:
poetry run pytest -v
poetry run pytest -m integration -v
make integration
```

Структура проєкту:
* [`app.py`](./app.py) — Flask-застосунок (`create_app`), ініціалізація таблиці SQLite (`init_db`), експорт завдань у JSON (`export_tasks`) та маршрути `GET /tasks`, `POST /tasks` і доданий `DELETE /tasks/<int:task_id>`;
* [`test_app.py`](./test_app.py) — 9 інтеграційних тестів із фікстурою `resources(tmp_path)` та маркером `@pytest.mark.integration`;
* [`pyproject.toml`](./pyproject.toml) та [`poetry.lock`](./poetry.lock) — залежності проєкту й реєстрація маркерів;
* [`Makefile`](./Makefile) та [`.gitignore`](./.gitignore) — автоматизація запуску тестів та ігнорування службових файлів і локальних `.db`.

---

#### 2. Які компоненти взаємодіють у кожному тесті

| Тест у [`test_app.py`](./test_app.py) | Компоненти, що взаємодіють | Що саме перевіряється |
| :--- | :--- | :--- |
| `test_create_task` | Flask (`POST /tasks`) → SQLite (`tasks.db`) → JSON (`tasks.json`) | Статус `201`, JSON-відповідь, фактичний рядок у SQLite та запис у `tasks.json`. |
| `test_get_tasks` | Flask (`POST /tasks`, `GET /tasks`) → SQLite | Створення двох завдань, статус `200` і коректний список у JSON-відповіді. |
| `test_create_task_requires_title` | Flask (`POST /tasks`) → валідація → файлова система (`tmp_path`) | Порожнє тіло `{}` повертає `400`, повідомлення про помилку, JSON-файл не створюється. |
| `test_create_task_without_title_field` | Flask (`POST /tasks`) → валідація → SQLite → файлова система | Запит без поля `title` (`{"description": ...}`) повертає `400`, БД залишається порожньою, JSON-файл відсутній. |
| `test_two_tasks_order_in_db` | Flask (`POST /tasks`) → SQLite (`tasks.db`) | Створення двох завдань і пряма перевірка їхніх `id` та порядку в таблиці SQLite (`ORDER BY id`). |
| `test_export_tasks_empty_list` | `init_db` (SQLite) → `export_tasks` → JSON (`tmp_path`) | Експорт із порожньої бази створює валідний JSON-файл із порожнім списком `[]`. |
| `test_corrupted_json_file` | Файлова система (`tmp_path`) → `json.loads` → `export_tasks` (SQLite → JSON) | Читання пошкодженого JSON (`"{invalid json"`) викликає `json.JSONDecodeError`, а повторний `export_tasks` перезаписує файл коректним JSON `[]`. |
| `test_delete_task` | Flask (`POST`, `DELETE /tasks/<id>`, `GET`) → SQLite → JSON (`tasks.json`) | Статус `200` (`{"deleted": 1}`), фактичне видалення рядка зі SQLite, оновлення `tasks.json` і підтвердження через `GET /tasks`. |
| `test_delete_nonexistent_task` | Flask (`DELETE /tasks/999`) → SQLite → файлова система | Видалення неіснуючого запису повертає `404` (`{"error": "Завдання не знайдено"}`), JSON-файл не створюється. |

---

#### 3. Перевірки HTTP-відповіді, SQLite та JSON-файла

Усі тести працюють із ізольованими тимчасовими ресурсами (`tmp_path / "tasks.db"` та `tmp_path / "tasks.json"`), тому робочі дані користувача не змінюються, а тимчасові файли видаляються автоматично після завершення тесту.

* **Доданий маршрут `DELETE /tasks/<int:task_id>` у [`app.py`](./app.py):**
  ```python
  @app.delete("/tasks/<int:task_id>")
  def delete_task(task_id: int):
      with sqlite3.connect(db_path) as connection:
          cursor = connection.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
          if cursor.rowcount == 0:
              return jsonify({"error": "Завдання не знайдено"}), 404
      export_tasks(db_path, export_path)
      return jsonify({"deleted": task_id}), 200
  ```

* **Перевірка HTTP (`200`, `201`, `400`, `404`) + JSON-відповіді (запит без `title`):**
  ```python
  response = client.post("/tasks", json={"description": "Завдання без поля title"})

  assert response.status_code == 400
  assert response.get_json() == {"error": "Поле title є обов'язковим"}
  ```

* **Перевірка фактичних записів та їхнього порядку в SQLite:**
  ```python
  with sqlite3.connect(db_path) as connection:
      rows = connection.execute("SELECT id, title FROM tasks ORDER BY id").fetchall()
  assert rows == [(1, "Перше завдання"), (2, "Друге завдання")]
  ```

* **Перевірка JSON-файла (порожній список, пошкоджений JSON та синхронізація після `DELETE`):**
  ```python
  # Порожній список
  export_tasks(db_path, export_path)
  assert json.loads(export_path.read_text(encoding="utf-8")) == []

  # Пошкоджений JSON
  export_path.write_text("{invalid json", encoding="utf-8")
  with pytest.raises(json.JSONDecodeError):
      json.loads(export_path.read_text(encoding="utf-8"))

  # Видалення із SQLite та JSON після DELETE /tasks/1
  response = client.delete(f"/tasks/{first_id}")
  assert response.status_code == 200
  assert response.get_json() == {"deleted": first_id}
  assert json.loads(export_path.read_text(encoding="utf-8")) == [
      {"id": second_id, "title": "Друге завдання"}
  ]
  ```

---

#### 4. Результати виконання `pytest`

Запуск усіх 9 інтеграційних тестів (`pytest -v`):

```text
(.venv) PS C:\lab07_integration> pytest -v
============================================ test session starts =============================================
platform win32 -- Python 3.12.7, pytest-9.2.0, pluggy-1.7.0 -- C:\lab07_integration\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\lab07_integration
configfile: pyproject.toml
testpaths: .
plugins: cov-7.1.0
collected 9 items

test_app.py::test_create_task PASSED                                                                   [ 11%]
test_app.py::test_get_tasks PASSED                                                                     [ 22%]
test_app.py::test_create_task_requires_title PASSED                                                    [ 33%]
test_app.py::test_create_task_without_title_field PASSED                                               [ 44%]
test_app.py::test_two_tasks_order_in_db PASSED                                                         [ 55%]
test_app.py::test_export_tasks_empty_list PASSED                                                       [ 66%]
test_app.py::test_corrupted_json_file PASSED                                                           [ 77%]
test_app.py::test_delete_task PASSED                                                                   [ 88%]
test_app.py::test_delete_nonexistent_task PASSED                                                       [100%]

============================================= 9 passed in 0.14s ==============================================
```

![Результат виконання pytest -v](pictures/pytest_all_v.png)

Вибірковий запуск окремих тестів (`test_create_task` та `test_delete_task`):

```text
(.venv) PS C:\lab07_integration> pytest test_app.py::test_create_task
============================================ test session starts =============================================
platform win32 -- Python 3.12.7, pytest-9.2.0, pluggy-1.7.0
rootdir: C:\lab07_integration
configfile: pyproject.toml
testpaths: .
plugins: cov-7.1.0
collected 1 item

test_app.py .                                                                                          [100%]

============================================= 1 passed in 0.08s ==============================================

(.venv) PS C:\lab07_integration> pytest test_app.py::test_delete_task -v
============================================ test session starts =============================================
platform win32 -- Python 3.12.7, pytest-9.2.0, pluggy-1.7.0 -- C:\lab07_integration\.venv\Scripts\python.exe
cachedir: .pytest_cache
rootdir: C:\lab07_integration
configfile: pyproject.toml
testpaths: .
plugins: cov-7.1.0
collected 1 item

test_app.py::test_delete_task PASSED                                                                   [100%]

============================================= 1 passed in 0.09s ==============================================
```

![Запуск окремих тестів test_create_task і test_delete_task](pictures/pytest_single_and_delete.png)

---

#### 5. Різниця між юніт-тестом, інтеграційним тестом та системним тестом

| Рівень тестування | Що перевіряє | Ресурси та ізоляція |
| :--- | :--- | :--- |
| **Юніт-тест** | Одну окрему функцію або метод ізольовано від решти системи. | Зовнішні залежності (ввід, БД, мережу) зазвичай замінюють на `mock`. |
| **Інтеграційний тест** | Спільну роботу кількох реальних компонентів (у цій роботі: Flask HTTP-маршрути + SQLite + JSON-файл). | Використовує реальну тимчасову БД та файли у `tmp_path` — ніколи не чіпає робочу БД користувача. |
| **Системний тест (E2E)** | Роботу всієї програми цілком у середовищі, максимально наближеному до кінцевого користувача. | Запущений вебсервер, реальна інфраструктура, інтерфейс або зовнішні HTTP-запити. |

---

### Висновок:

* **Що зроблено в роботі:** Протестовано Flask-застосунок із реальною базою даних SQLite та експортом у JSON через `tmp_path`: додано тести для порожнього списку й пошкодженого JSON-файла, перевірку порядку двох завдань безпосередньо в SQLite, перевірку `POST /tasks` без поля `title`, реалізовано маршрут `DELETE /tasks/<int:task_id>` (зі статусами `200` і `404`) та інтеграційні тести, які підтверджують видалення запису з БД і JSON-файла.
* **Чи досягнуто мети роботи:** Так, мету роботи повністю досягнуто — усі 9 інтеграційних тестів успішно проходять та перевіряють наскрізну взаємодію HTTP, SQLite і файлової системи.
* **Які нові знання отримано:** Опановано роботу з тестовим клієнтом Flask (`app.test_client()`), фікстурою `tmp_path` для ізоляції тимчасової бази SQLite і JSON-файлів, перевірку реального стану БД після HTTP-запитів, обробку `DELETE`-маршрутів із параметром `<int:task_id>`, а також чітке розмежування юніт-, інтеграційних і системних тестів.
* **Чи вдалось відповісти на всі питання задані в ході роботи:** Так, у звіті детально описано взаємодію компонентів у кожному тесті, наведено перевірки HTTP, SQLite та JSON і порівняно рівні тестування.
* **Чи вдалось виконати всі завдання:** Так, виконано всі обов'язкові (⭐) та додаткові (🔥) завдання четвертої частини роботи.
* **Чи виникли складності у виконанні завдання:** Особливу увагу приділили тому, щоб після `DELETE /tasks/<int:task_id>` повторно викликати `export_tasks(db_path, export_path)` для синхронізації JSON-файла, а у випадку неіснуючого `task_id` коректно повертати статус `404` без створення порожнього файлу експорту.
* **Чи подобається такий формат здачі роботи (Feedback):** Так, інтеграційні тести на реальному прикладі Flask + SQLite + JSON дуже наочно показують, як перевіряти вебзастосунки без запуску окремого сервера.
* **Побажання для покращення (Suggestions):** У `create_task` варто додатково додати перевірку типу поля `title` (на випадок, якщо клієнт передасть число або `null` замість рядка), щоб замість `AttributeError` завжди повертався статус `400`.
