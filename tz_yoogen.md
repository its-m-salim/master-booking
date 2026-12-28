# ТЗ для yoogen — «Запись к мастеру»

Твоя часть: репозиторий, каркас, приложения `services`, `bookings`, `reviews`, финальная сборка и README.
Приложение `accounts` делает mahmud.

---

## 0. Общие договорённости (одинаковы у обоих)

- Проект `server`, приложения: `accounts`, `services`, `bookings`, `reviews`.
- В `User` есть поля `role` (`client` или `master`) и `phone`. Эти названия не менять: на них опирается весь проект.
- Все URL начинаются с `/api/`. У каждого приложения свой `urls.py`.
- Списки выдаются по 10 записей на страницу.
- Токен передаётся в заголовке `Authorization: Bearer <access>`.
- Коды ответов: 200 успех, 201 создано, 204 удалено, 400 неверные данные, 401 нет входа, 403 нельзя, 404 не найдено.

---

## 1. Репозиторий

Один раз настрой Git (имя будет видно в истории) и вход в GitHub. Команды для Arch, на Fedora вместо первой: `sudo dnf install git gh`.

```bash
sudo pacman -S git github-cli
git config --global user.name "yoogen"
git config --global user.email "твоя почта от GitHub"
gh auth login
```

В `gh auth login` выбери GitHub.com → HTTPS → Login with a web browser.

1. На GitHub: New repository → имя `master-booking` → отметь Add a README → Create.
2. Settings → Collaborators → Add people → ник mahmud. Он должен принять приглашение.
3. Склонируй:

```bash
git clone https://github.com/ТВОЙ_НИК/master-booking.git
cd master-booking
```

## 2. Каркас (сделать первым)

**Шаг 1. Окружение, проект, приложения** (точка в конце `startproject` обязательна):

```bash
python -m venv venv
source venv/bin/activate
pip install django djangorestframework djangorestframework-simplejwt python-dotenv
pip freeze > requirements.txt
django-admin startproject server .
python manage.py startapp accounts
python manage.py startapp services
python manage.py startapp bookings
python manage.py startapp reviews
printf "venv/\n.env\ndb.sqlite3\n__pycache__/\n" > .gitignore
echo "SECRET_KEY=" > .env.example
python -c "from django.core.management.utils import get_random_secret_key as k; print('SECRET_KEY=\'' + k() + '\'')" > .env
```

**Шаг 2. `server/settings.py`:**

- сверху импортируй `os` и `load_dotenv`, вызови `load_dotenv()`;
- `SECRET_KEY` замени на чтение `os.getenv('SECRET_KEY')`, старый ключ удали;
- в `INSTALLED_APPS` добавь `rest_framework`, `rest_framework_simplejwt`, `rest_framework_simplejwt.token_blacklist`, `accounts`, `services`, `bookings`, `reviews`;
- в `REST_FRAMEWORK`: `DEFAULT_AUTHENTICATION_CLASSES` = `rest_framework_simplejwt.authentication.JWTAuthentication`, `DEFAULT_PAGINATION_CLASS` = `rest_framework.pagination.PageNumberPagination`, `PAGE_SIZE` = 10;
- `TIME_ZONE = 'Asia/Dushanbe'`;
- `AUTH_USER_MODEL = 'accounts.User'`.

**Шаг 3.** В `accounts/models.py` сделай пустой класс `User`, наследника `AbstractUser` (внутри только `pass`). Поля добавит mahmud.

**Шаг 4.** В каждом из четырёх приложений создай `urls.py` с пустым `urlpatterns`. В `server/urls.py` подключи все четыре через `include` с префиксом `api/`.

**Шаг 5. Миграции и запуск** (только после шага 3):

```bash
python manage.py makemigrations accounts
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

**Шаг 6. Отправка** (остановить сервер: Ctrl+C):

```bash
git status
git add .
git commit -m "Add project skeleton"
git push origin main
```

В `git status` не должно быть `venv`, `.env`, `db.sqlite3`. Это единственный прямой push в `main`. Напиши mahmud: «каркас готов».

---

## 3. Приложение `services`

### Модели

**Category**: `name` (уникальное). Добавляется только через админку.

**Service**:

| Поле | Тип | Правило |
|---|---|---|
| master | связь с User | ставит сервер |
| category | связь с Category | удаление категории с услугами запрещено |
| name | строка до 100 | не пустая |
| description | текст | можно пустое |
| price | Decimal | больше 0 |
| duration_minutes | целое | от 10 до 300 |

У одного мастера не может быть двух услуг с одинаковым названием.

### Эндпоинты

| Метод и URL | Кто | Что делает |
|---|---|---|
| GET `/api/categories/` | все | список категорий |
| GET `/api/services/` | все | список услуг |
| GET `/api/services/{id}/` | все | одна услуга |
| POST `/api/services/` | мастер | создать |
| PATCH, DELETE `/api/services/{id}/` | владелец | изменить, удалить |

Список: фильтры `?master=` и `?category=`, поиск `?search=` по названию, сортировка `?ordering=price` или `-price`.

Пример тела POST: `{"category": 1, "name": "Стрижка", "price": "50.00", "duration_minutes": 40}`

### Подсказки

- `ModelViewSet`. `master` записывай в `perform_create` из `request.user`.
- Напиши два permission: «это мастер» и «это владелец объекта».
- Поиск и сортировка: `SearchFilter` и `OrderingFilter`. Фильтры по `master` и `category` можно сделать в `get_queryset`.
- Если услугу нельзя удалить из-за записей, верни 400 с понятным текстом, а не ошибку 500.

---

## 4. Приложение `bookings`

### Модели

**Slot** (свободное окно): `master`, `start_at`. Пара «мастер + время» уникальна.

**Booking** (запись):

| Поле | Правило |
|---|---|
| client | ставит сервер |
| slot | связь с окном, удаление занятого окна запрещено |
| service | связь с услугой, удаление запрещено |
| price | копия цены услуги в момент записи |
| status | `active` (по умолчанию), `done`, `cancelled` |
| comment | пожелание клиента, можно пустое |
| created_at | ставится само |

Зачем `price`: если мастер потом поднимет цену, старые записи и доход не изменятся.

Окно **занято**, если по нему есть запись `active` или `done`. Добавь в модель `UniqueConstraint` на `slot` с условием на эти два статуса. Тогда даже два одновременных запроса не создадут две брони.

### Эндпоинты окон

| Метод и URL | Кто | Что делает |
|---|---|---|
| GET `/api/slots/` | все | только будущие свободные, фильтры `?master=` и `?date=2026-12-28` |
| POST `/api/slots/` | мастер | создать одно окно |
| DELETE `/api/slots/{id}/` | владелец | удалить, если записей нет |
| POST `/api/slots/generate/` | мастер | создать окна на день |

Тело `generate`: `{"date": "2026-12-28", "from": "09:00", "to": "12:00", "step": 60}`.
Результат: окна 09:00, 10:00, 11:00. Уже существующие и прошедшие пропускаются. `from` должно быть раньше `to`, `step` от 10 до 300.

`from` это слово Python, поэтому поле сериализатора с таким именем обычным способом не объявить. Проще назвать поля `time_from` и `time_to`.

### Эндпоинты записей

| Метод и URL | Кто | Что делает |
|---|---|---|
| GET `/api/bookings/` | вошедшие | клиент видит свои, мастер видит записи к себе; фильтр `?status=` |
| GET `/api/bookings/{id}/` | участники записи | подробности |
| POST `/api/bookings/` | клиент | тело: `slot`, `service`, `comment` |
| POST `/api/bookings/{id}/cancel/` | клиент или мастер | отменить |
| POST `/api/bookings/{id}/reschedule/` | клиент записи | тело: `slot` (новое окно) |
| POST `/api/bookings/{id}/done/` | мастер записи | отметить выполненной |

### Проверки

- Создание: окно свободно и в будущем; услуга и окно принадлежат одному мастеру.
- Отмена: статус `active`; клиент не может отменить позже чем за 1 час до начала, мастер может.
- Перенос: статус `active`; новое окно свободно, в будущем и у того же мастера.
- Выполнено: статус `active` и время окна уже наступило. Для теста измени время окна в админке.
- Обычных PATCH и DELETE у записей нет.

### Статистика мастера

GET `/api/stats/me/`, только мастер. Возвращает количество записей `active`, `done`, `cancelled`, доход (сумма `price` по `done`) и средний рейтинг.

### Подсказки

- Окна: `generics` или `ModelViewSet` только с нужными методами.
- Записи: `ModelViewSet` с ограниченными методами, действия через `@action`.
- Чужие записи прячь в `get_queryset`: тогда чужой id даст 404.
- Для статистики пригодятся `count`, `Sum`, `Avg`.

---

## 5. Приложение `reviews`

**Review**: `booking` (один отзыв на запись), `rating` (целое 1–5), `text` (можно пустое), `created_at`.

| Метод и URL | Кто | Что делает |
|---|---|---|
| POST `/api/reviews/` | клиент | тело: `booking`, `rating`, `text` |
| PATCH, DELETE `/api/reviews/{id}/` | автор | изменить, удалить |
| GET `/api/masters/{id}/reviews/` | все | отзывы мастера и средний рейтинг |

Проверки: запись своя, статус `done`, отзыва по ней ещё нет; при PATCH поле `booking` не меняется. Если отзывов нет, рейтинг `null`.

---

## 6. Порядок и Git

| Когда | Задача | Ветка |
|---|---|---|
| 26, вечер | репозиторий и каркас | `main` |
| 27, утро | `services` | `feature/services` |
| 27, день | окна и записи | `feature/bookings` |
| 27, после записей | перенос, отзывы | `feature/reviews` |
| 27, вечер | статистика, генерация окон | `feature/extra` |
| 28 | тесты и README | `feature/readme` |

Если не успеваешь, отложи сначала генерацию окон, потом статистику. Записи и отзывы важнее.

**Начало задачи:**

```bash
git switch main
git pull
python manage.py migrate
git switch -c feature/services
```

**Во время работы** (после изменения моделей и перед коммитом):

```bash
python manage.py makemigrations services
python manage.py migrate
git status
git add .
git commit -m "Add services CRUD"
```

Вместо `services` пиши своё приложение и название ветки.

**Отправка:** сначала забери чужие изменения в свою ветку, потом push.

```bash
git fetch origin
git merge origin/main
python manage.py migrate
git push -u origin feature/services
```

Если открылся редактор с сообщением merge, сохрани и закрой (в nano: Ctrl+O, Enter, Ctrl+X; в vim: `:wq`).

На GitHub: Compare & pull request → Create pull request → mahmud смотрит вкладку Files changed → Merge pull request. После merge:

```bash
git switch main
git pull
git branch -d feature/services
```

**Если что-то пошло не так:**

| Ситуация | Что делать |
|---|---|
| Начал писать прямо в `main`, коммита ещё нет | `git switch -c feature/название` (изменения перейдут в ветку) |
| Нужно переключиться, а работа не готова | `git stash`, потом вернуться и `git stash pop` |
| Конфликт после `git merge` | открыть файлы из `git status`, выбрать нужный код, убрать `<<<<<<<`, `=======`, `>>>>>>>`, затем `git add .` и `git commit` |
| Запутался в merge и хочешь отменить | `git merge --abort` |

---

## 7. Финальная проверка (Postman)

- [ ] Мастер создаёт услугу и окно.
- [ ] Клиент бронирует; второй клиент на то же окно получает 400.
- [ ] Клиент не может создать услугу (403).
- [ ] Окно в прошлом не создаётся.
- [ ] Отмена освобождает окно.
- [ ] Перенос освобождает старое окно.
- [ ] Отзыв до `done` невозможен, после возможен один раз.
- [ ] Чужую запись не видно.
- [ ] Проект запускается с чистого клона по README.

README: описание, команда и кто что делал, установка, `.env`, запуск, список эндпоинтов.

### Как проверять в Postman

1. Запусти `python manage.py runserver`, адрес `http://127.0.0.1:8000/api/...`. В конце URL ставь `/`.
2. Категории добавь в админке `http://127.0.0.1:8000/admin/` (модель зарегистрируй в `services/admin.py`).
3. Отправь POST на `/api/auth/login/`, скопируй `access`.
4. В запросе: Authorization → Bearer Token → вставь токен.
5. Тело: Body → raw → JSON.

### Проверка чистого клона

```bash
cd /tmp
git clone https://github.com/ТВОЙ_НИК/master-booking.git
cd master-booking
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
cp ~/путь_к_проекту/.env .
python manage.py migrate
python manage.py runserver
```
