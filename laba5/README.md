[![Python application](https://github.com/USERNAME/REPO/actions/workflows/python-app.yml/badge.svg)](https://github.com/USERNAME/REPO/actions/workflows/python-app.yml)
[![Manual and Scheduled Workflow](https://github.com/USERNAME/REPO/actions/workflows/manual-scheduled.yml/badge.svg)](https://github.com/USERNAME/REPO/actions/workflows/manual-scheduled.yml)

# Звіт до роботи

## Тема: Автоматизація за допомогою GitHub Actions (Робота №08)

### Мета роботи:
Навчитися налаштовувати базову автоматизацію у GitHub Actions: створювати та редагувати YAML-файли workflow у `.github/workflows/`, запускати Python-програму й тести з попередніх робіт, налаштовувати ручний запуск (`workflow_dispatch` із вхідним параметром) і розклад (`schedule` / `cron`), створювати кілька workflow та `jobs`, задавати умови виконання (`if:`) і додавати баджі статусу до `README.md`.

---

### Виконання роботи

#### 1. Створення двох workflow у `.github/workflows/`
У папці `.github/workflows/` створено два окремих файли з різними назвами у полі `name:`, тому у вкладці **Actions** вони відображаються як два незалежні workflow:

| Файл | Назва (`name:`) | Тригери (`on:`) | Завдання (`jobs`) | Призначення |
| :--- | :--- | :--- | :--- | :--- |
| [`.github/workflows/python-app.yml`](./.github/workflows/python-app.yml) | `Python application` | `push`, `pull_request` (`main`), `workflow_dispatch` | `build` (`Run and Test Python App`) | Встановлення `pytest`, запуск [`app.py`](./app.py) з попередньої лабораторної та виконання тестів [`test_app.py`](./test_app.py). |
| [`.github/workflows/manual-scheduled.yml`](./.github/workflows/manual-scheduled.yml) | `Manual and Scheduled Workflow` | `workflow_dispatch` (параметр `name`), `schedule` (`cron`) | `job_one`, `job_two` | Ручний запуск із вхідним параметром, запуск за розкладом, два завдання та умовне виконання кроків через `if:`. |

![Список workflow у вкладці Actions](pictures/actions_workflows.png)

---

#### 2. Редагування базового workflow `Python application`
На основі шаблону **Python application** у [`.github/workflows/python-app.yml`](./.github/workflows/python-app.yml) налаштовано послідовні кроки:
1. Отримання коду (`actions/checkout@v4`) та встановлення Python `3.12` (`actions/setup-python@v5`).
2. Встановлення `pytest` (`pip install pytest`).
3. **Запуск Python-файла з попередньої лабораторної роботи ([`app.py`](./app.py)):**
   ```yaml
   - name: Run Python program from previous lab
     run: |
       python app.py
   ```
4. Автоматичний запуск тестів (`pytest -v`).

---

#### 3. Ручний запуск (`workflow_dispatch`), розклад (`cron`), кілька `jobs` та умова (`if:`)
У файлі [`.github/workflows/manual-scheduled.yml`](./.github/workflows/manual-scheduled.yml) налаштовано:

* **Ручний запуск із параметром `name`** (`workflow_dispatch`, значення за замовчуванням `"Executer"`).
* **Запуск за розкладом (`schedule`):**
  ```yaml
  schedule:
    # Щосереди о 14:00 UTC
    - cron: '0 14 * * 3'
  ```
  Workflow запущено вручну один раз, щоб продемонструвати роботу без зайвого використання безкоштовних хвилин GitHub Actions.
* **Два завдання (`jobs`):** `job_one` (`Run first job`) виводить тип події запуску, а `job_two` (`Run greeting job`) перевіряє умову `if:`:
  ```yaml
  - name: Send greeting
    if: github.event_name == 'workflow_dispatch' && github.event.inputs.name != 'Executer'
    env:
      USER_NAME: ${{ github.event.inputs.name }}
    run: |
      echo "Hello, $USER_NAME!"
  ```
  Якщо під час ручного запуску передано власне ім'я (відмінне від `'Executer'`), виконується крок **Send greeting**, а крок **Skip notice** пропускається (`Skipped`). Якщо залишити `'Executer'` або запустити за розкладом — навпаки, пропускається **Send greeting**.

![Результат виконання завдань і умови if у вкладці Actions](pictures/actions_jobs_result.png)

---

#### 4. Баджі статусу
На початку файлу `README.md` додано баджі статусу для обох workflow, створені через меню **Actions → Workflow → `...` → Create status badge**. Вони відображають актуальний стан останнього запуску кожного workflow.

---

### Висновок:

* **Що зроблено в роботі:** Налаштовано два окремих workflow у `.github/workflows/` (`python-app.yml` і `manual-scheduled.yml`), додано крок запуску `app.py` з попередньої роботи та тестів `pytest`, налаштовано ручний запуск (`workflow_dispatch` із параметром `name`), розклад `cron` (`0 14 * * 3`), два завдання (`job_one` та `job_two`), умовне виконання кроків через `if:` і баджі статусу в `README.md`.
* **Чи досягнуто мети роботи:** Так, мету роботи повністю досягнуто — обидва workflow коректно відображаються та виконуються у вкладці Actions.
* **Які нові знання отримано:** Опановано структуру YAML-файлів GitHub Actions (`name`, `on`, `jobs`, `steps`, `env`, `if`), роботу з `workflow_dispatch` і вхідними параметрами, синтаксис `cron`-розкладів та додавання баджів статусу у `README.md`.
* **Чи вдалось відповісти на всі питання задані в ході роботи:** Так, розглянуто і практично перевірено всі тригери, умови виконання та статус-баджі.
* **Чи вдалось виконати всі завдання:** Так, виконано всі основні завдання лабораторної роботи.
* **Чи виникли складності у виконанні завдання:** Особливу увагу приділили коректним відступам у YAML-файлах та розміщенню папки `.github/workflows/` саме в корені репозиторію, щоб GitHub Actions автоматично розпізнав обидва workflow.
* **Чи подобається такий формат здачі роботи (Feedback):** Так, налаштування реальних workflow у GitHub Actions добре показує, як працює автоматична перевірка коду.
* **Побажання для покращення (Suggestions):** Додати в методичку коротку примітку, що папка `.github/workflows/` обов'язково має бути в корені репозиторію, а для безпечної передачі тексту з `inputs` краще використовувати змінну середовища `env:`.
