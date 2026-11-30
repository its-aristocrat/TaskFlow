# TaskFlow — Full-stack Task Manager

Учебное веб-приложение для демонстрации Frontend, Backend, Database и Git/GitHub.

## Возможности
- CRUD задач: создание, просмотр, изменение статуса и удаление.
- Статусы: к выполнению, в работе, завершено.
- Приоритеты, срок выполнения, поиск.
- Статистика по задачам и адаптивный интерфейс.

## Технологии
- Frontend: HTML5, CSS3, JavaScript, Fetch API.
- Backend: Python 3, Flask, REST API.
- Database: SQLite, SQL.
- Version control: Git, GitHub.

## Запуск (Windows 10/11)
1. Установи Python 3.10+.
2. Открой PowerShell в папке проекта.
3. Создай окружение и установи зависимости:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

4. Запусти сервер:

```powershell
python app.py
```

5. Открой http://127.0.0.1:5000

SQLite-файл `taskflow.db` создаётся автоматически. Он исключён из Git.

## REST API
| Метод | URL | Назначение |
|---|---|---|
| GET | `/api/tasks` | Список задач; фильтры `status`, `search` |
| POST | `/api/tasks` | Создать задачу |
| PATCH | `/api/tasks/<id>` | Изменить поля задачи |
| DELETE | `/api/tasks/<id>` | Удалить задачу |
| GET | `/api/stats` | Статистика |

## Структура
```text
taskflow_fullstack/
├── app.py
├── requirements.txt
├── README.md
├── .gitignore
├── templates/index.html
├── static/app.js
├── static/styles.css
└── tests/test_api.py
```

## Публикация на GitHub
Создай пустой репозиторий на https://github.com/new с именем `taskflow-fullstack`. Не добавляй туда README или .gitignore (они уже есть в проекте). В терминале из папки проекта выполни:

```bash
git init
git add .
git commit -m "Initial commit: TaskFlow full-stack app"
git branch -M main
git remote add origin https://github.com/ТВОЙ-ЛОГИН/taskflow-fullstack.git
git push -u origin main
```

Подставь свой GitHub-логин вместо `ТВОЙ-ЛОГИН`.

Для следующих реальных изменений используй отдельные коммиты, например `Add task CRUD API`, `Build responsive dashboard`, `Add API tests`. Не имитируй историю коммитов: фиксируй реальные изменения.

## Тесты
```bash
python -m pip install pytest
python -m pytest -q
```

## Что рассказать при защите
Frontend отображает интерфейс и отправляет HTTP-запросы через Fetch API. Backend на Flask принимает запросы, валидирует данные и возвращает JSON. SQLite хранит задачи между перезапусками. REST API реализует CRUD. Git фиксирует версии проекта, GitHub хранит удалённый репозиторий и историю изменений.

## Ограничения
Это локальная учебная версия без регистрации пользователей и production-развёртывания. Для реального многопользовательского сервиса потребуются аутентификация, CSRF-защита, миграции БД и production-сервер.
