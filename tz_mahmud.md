# ТЗ для mahmud — «Запись к мастеру»

Твоя часть: приложение `accounts` (регистрация, вход, профиль, мастера, избранное).
Остальные приложения и репозиторий делает yoogen.

Таджикская версия находится в конце файла.

---

## 1. О проекте

REST API для записи в барбершоп или салон. Мастер выставляет услуги и свободное время, клиент бронирует. Две роли: `client` и `master`.

## 2. Начало работы

Нужны Python и Git (на Windows установи Git for Windows). Прими приглашение на GitHub и дождись от yoogen сообщения «каркас готов». Потом (вставь свою почту и ник yoogen):

```bash
git config --global user.name "mahmud"
git config --global user.email "your_github_email"
git clone https://github.com/YOOGEN_USERNAME/master-booking.git
cd master-booking
```

**Linux:**

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -c "from django.core.management.utils import get_random_secret_key as k; print('SECRET_KEY=\'' + k() + '\'')" > .env
python manage.py migrate
python manage.py runserver
```

**Windows** (если `activate` запрещён, сначала выполни в PowerShell `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`):

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -c "from django.core.management.utils import get_random_secret_key as k; open('.env','w').write('SECRET_KEY=\'' + k() + '\'')"
python manage.py migrate
python manage.py runserver
```

Если открывается `http://127.0.0.1:8000/admin/`, всё готово. Остановить сервер: Ctrl+C. Перед каждой работой активируй venv. Ты работаешь **только в папке `accounts`**. Если GitHub просит войти при push, войди через браузер (на Linux: `gh auth login`).

## 3. Модели

Всё это пишется в `accounts/models.py`. Класс `User` в каркасе уже есть: замени в нём `pass` на поля.

**User** (наследуется от `AbstractUser`)

| Поле | Тип | Ограничение |
|---|---|---|
| `role` | `CharField` | `max_length=6`, `choices=[('client', 'Client'), ('master', 'Master')]`, `default='client'` |
| `phone` | `CharField` | `max_length=13`, `unique=True`, `null=True`, `blank=True`, `validators=[RegexValidator(r'^\+992\d{9}$')]` |

**MasterProfile**

| Поле | Тип | Ограничение |
|---|---|---|
| `user` | `OneToOneField` | `settings.AUTH_USER_MODEL`, `on_delete=models.CASCADE`, `related_name='master_profile'` |
| `bio` | `TextField` | `blank=True` |
| `experience_years` | `PositiveSmallIntegerField` | `default=0`, `validators=[MaxValueValidator(60)]` |
| `address` | `CharField` | `max_length=255`, `blank=True` |

**Favorite**

| Поле | Тип | Ограничение |
|---|---|---|
| `client` | `ForeignKey` | `settings.AUTH_USER_MODEL`, `on_delete=models.CASCADE`, `related_name='favorites'` |
| `master` | `ForeignKey` | `settings.AUTH_USER_MODEL`, `on_delete=models.CASCADE`, `related_name='favorited_by'` |
| `created_at` | `DateTimeField` | `auto_now_add=True` |

В `class Meta` у `Favorite`: `UniqueConstraint(fields=['client', 'master'], name='unique_favorite')`.

Пояснения:

- `phone` имеет `null=True`, чтобы `createsuperuser` без телефона не нарушал `unique`. При регистрации сделай телефон обязательным в сериализаторе.
- `related_name` у `Favorite` должны быть разными, потому что оба поля ссылаются на `User`.
- `MasterProfile` создаётся сам при регистрации мастера. Профиль из кода: `user.master_profile`.
- Названия `role`, `phone` и значения `client`, `master` не менять: их использует yoogen.

После изменений: `makemigrations accounts`, `migrate`. Файлы миграций коммитить.

## 4. Эндпоинты

| Метод и URL | Кто | Что делает |
|---|---|---|
| POST `/api/auth/register/` | все | регистрация |
| POST `/api/auth/login/` | все | получить `access` и `refresh` |
| POST `/api/auth/refresh/` | все | новый `access` |
| POST `/api/auth/logout/` | вошедшие | `refresh` попадает в чёрный список |
| GET, PATCH `/api/auth/me/` | вошедшие | свой профиль |
| POST `/api/auth/change-password/` | вошедшие | сменить пароль |
| GET `/api/masters/` | все | список мастеров, поиск `?search=` |
| GET `/api/masters/{id}/` | все | один мастер |
| GET `/api/favorites/` | клиент | мои избранные |
| POST `/api/favorites/` | клиент | добавить, тело: `master` |
| DELETE `/api/favorites/{id}/` | клиент | убрать |

## 5. Подробности

### Регистрация

Тело:
`{"username": "ali", "password": "Str0ngPass!", "password2": "Str0ngPass!", "phone": "+992900000000", "role": "client"}`

- Пароли должны совпадать, пароль не короче 8 символов.
- `password` и `password2` только для записи, в ответе их нет.
- Пароль сохранять через `create_user`, иначе он запишется открытым текстом и вход не заработает.
- Для роли `master` сразу создать `MasterProfile`.
- Ответ 201.

### Вход, обновление, выход

- Для входа и обновления используй готовые view из SimpleJWT.
- Выход: тело `{"refresh": "..."}`. Неверный или уже использованный токен даёт 400. Старый `access` продолжает работать до конца своего срока, это нормально.

### Профиль

- GET показывает `id`, `username`, `phone`, `role`, имя, фамилию; у мастера ещё данные `MasterProfile`.
- PATCH меняет телефон, имя, фамилию; мастер ещё `bio`, опыт, адрес.
- `role` и `username` менять нельзя.

### Смена пароля

Тело: `old_password`, `new_password`. Проверить старый (`check_password`), новый не короче 8, сохранить через `set_password`.

### Мастера

Только пользователи с ролью `master`. Показывать `id`, имя, фамилию, `username`, `bio`, опыт, адрес. Телефон и пароль не показывать. Поиск по `username`, имени и адресу.

### Избранное

- `client` берётся из токена.
- Добавить можно только мастера, и только один раз (иначе 400).
- Клиент видит и удаляет только своё.

## 6. Порядок и Git

| Когда | Задача | Ветка |
|---|---|---|
| 27, до 12:00 | поля `User`, регистрация, вход | `feature/auth` |
| 27, день | профиль, выход, пароль | `feature/profile` |
| 27, вечер | мастера, избранное | `feature/masters` |
| 28 | тесты вместе | — |

Первую задачу сдай как можно раньше: без `role` yoogen не сможет проверить права.

**1. Начало задачи:**

```bash
git switch main
git pull
python manage.py migrate
git switch -c feature/auth
```

**2. Пишешь код, проверяешь в Postman, затем отправляешь:**

```bash
python manage.py makemigrations accounts
python manage.py migrate
git status
git add .
git commit -m "Add registration and login"
git fetch origin
git merge origin/main
git push -u origin feature/auth
```

Для следующих задач меняй название ветки и текст коммита. В `git status` не должно быть `.env`, `db.sqlite3`, `venv`. Если открылся редактор: в nano Ctrl+O, Enter, Ctrl+X; в vim `:wq`.

**3.** На GitHub: Compare & pull request → Create pull request → позови yoogen. Он проверит и нажмёт Merge.

**4. После merge:**

```bash
git switch main
git pull
git branch -d feature/auth
```

Не пушить прямо в `main`. Общие файлы (`settings.py`, `server/urls.py`, `requirements.txt`) менять только после согласования с yoogen.

**Конфликт:** открой файлы, указанные в `git status`, вместе с yoogen выберите нужный код, удалите `<<<<<<<`, `=======`, `>>>>>>>`, затем `git add .` и `git commit`. Отменить merge: `git merge --abort`.

## 7. Проверка

- [ ] Регистрация клиента и мастера.
- [ ] Повтор телефона или разные пароли дают 400.
- [ ] Вход выдаёт токены, `me` без токена даёт 401.
- [ ] `role` через PATCH не меняется.
- [ ] После выхода `refresh` не работает.
- [ ] Старый пароль после смены не подходит.
- [ ] В списке мастеров нет клиентов.
- [ ] Мастера нельзя добавить в избранное дважды.

### Как проверять в Postman

1. Запусти `python manage.py runserver`. Адрес: `http://127.0.0.1:8000/api/auth/register/` (слэш в конце обязателен).
2. POST → Body → raw → JSON, вставь пример тела из раздела 5.
3. Сделай POST на `/api/auth/login/` с `username` и `password`, скопируй `access`.
4. В защищённом запросе: Authorization → Bearer Token → вставь `access`.

---
---

# Нусхаи тоҷикӣ: вазифа барои mahmud — «Навбат ба усто»

Қисми ту: барномаи `accounts` (бақайдгирӣ, воридшавӣ, профил, устоҳо, дӯстдоштаҳо).
Барномаҳои дигар ва репозиторийро yoogen месозад.

## 1. Дар бораи лоиҳа

REST API барои навбат гирифтан ба сартарошхона ё салон. Усто хизматрасониҳо ва вақти холиро мегузорад, мизоҷ вақтро банд мекунад. Ду нақш: `client` (мизоҷ) ва `master` (усто).

## 2. Оғози кор

Python ва Git лозиманд (дар Windows Git for Windows-ро насб кун). Даъватро дар GitHub қабул кун ва интизор шав, то yoogen нависад, ки «каркас тайёр». Баъд (почтаи худ ва ники yoogen-ро гузор):

```bash
git config --global user.name "mahmud"
git config --global user.email "your_github_email"
git clone https://github.com/YOOGEN_USERNAME/master-booking.git
cd master-booking
```

**Linux:**

```bash
python -m venv venv
source venv/bin/activate
pip install -r requirements.txt
python -c "from django.core.management.utils import get_random_secret_key as k; print('SECRET_KEY=\'' + k() + '\'')" > .env
python manage.py migrate
python manage.py runserver
```

**Windows** (агар `activate` манъ бошад, аввал дар PowerShell `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`-ро иҷро кун):

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
python -c "from django.core.management.utils import get_random_secret_key as k; open('.env','w').write('SECRET_KEY=\'' + k() + '\'')"
python manage.py migrate
python manage.py runserver
```

Агар `http://127.0.0.1:8000/admin/` кушода шавад, ҳама чиз тайёр. Боздоштани сервер: Ctrl+C. Пеш аз ҳар кор venv-ро фаъол кун. Ту **танҳо дар ҷузвдони `accounts`** кор мекунӣ. Агар GitHub ҳангоми push воридшавӣ пурсад, тавассути браузер ворид шав (дар Linux: `gh auth login`).

## 3. Моделҳо

Ҳамаи ин дар `accounts/models.py` навишта мешавад. Синфи `User` дар каркас аллакай ҳаст: ба ҷойи `pass` майдонҳоро навис.

**User** (меросхӯри `AbstractUser`)

| Майдон | Навъ | Маҳдудият |
|---|---|---|
| `role` | `CharField` | `max_length=6`, `choices=[('client', 'Client'), ('master', 'Master')]`, `default='client'` |
| `phone` | `CharField` | `max_length=13`, `unique=True`, `null=True`, `blank=True`, `validators=[RegexValidator(r'^\+992\d{9}$')]` |

**MasterProfile**

| Майдон | Навъ | Маҳдудият |
|---|---|---|
| `user` | `OneToOneField` | `settings.AUTH_USER_MODEL`, `on_delete=models.CASCADE`, `related_name='master_profile'` |
| `bio` | `TextField` | `blank=True` |
| `experience_years` | `PositiveSmallIntegerField` | `default=0`, `validators=[MaxValueValidator(60)]` |
| `address` | `CharField` | `max_length=255`, `blank=True` |

**Favorite**

| Майдон | Навъ | Маҳдудият |
|---|---|---|
| `client` | `ForeignKey` | `settings.AUTH_USER_MODEL`, `on_delete=models.CASCADE`, `related_name='favorites'` |
| `master` | `ForeignKey` | `settings.AUTH_USER_MODEL`, `on_delete=models.CASCADE`, `related_name='favorited_by'` |
| `created_at` | `DateTimeField` | `auto_now_add=True` |

Дар `class Meta`-и `Favorite`: `UniqueConstraint(fields=['client', 'master'], name='unique_favorite')`.

Шарҳ:

- `phone` `null=True` дорад, то `createsuperuser` бе телефон `unique`-ро вайрон накунад. Ҳангоми бақайдгирӣ телефонро дар сериализатор ҳатмӣ кун.
- `related_name`-ҳои `Favorite` бояд гуногун бошанд, чунки ҳарду майдон ба `User` ишора мекунанд.
- `MasterProfile` ҳангоми бақайдгирии усто худаш сохта мешавад. Профил аз код: `user.master_profile`.
- Номҳои `role`, `phone` ва қиматҳои `client`, `master`-ро иваз накун: yoogen онҳоро истифода мебарад.

Баъди тағйирот: `makemigrations accounts`, `migrate`. Файлҳои миграцияро commit кун.

## 4. Эндпоинтҳо

| Метод ва URL | Кӣ | Чӣ мекунад |
|---|---|---|
| POST `/api/auth/register/` | ҳама | бақайдгирӣ |
| POST `/api/auth/login/` | ҳама | гирифтани `access` ва `refresh` |
| POST `/api/auth/refresh/` | ҳама | `access`-и нав |
| POST `/api/auth/logout/` | воридшудагон | `refresh` ба рӯйхати сиёҳ меравад |
| GET, PATCH `/api/auth/me/` | воридшудагон | профили худ |
| POST `/api/auth/change-password/` | воридшудагон | иваз кардани парол |
| GET `/api/masters/` | ҳама | рӯйхати устоҳо, ҷустуҷӯ `?search=` |
| GET `/api/masters/{id}/` | ҳама | як усто |
| GET `/api/favorites/` | мизоҷ | дӯстдоштаҳои ман |
| POST `/api/favorites/` | мизоҷ | илова кардан, бадана: `master` |
| DELETE `/api/favorites/{id}/` | мизоҷ | хориҷ кардан |

## 5. Тафсилот

### Бақайдгирӣ

Бадана:
`{"username": "ali", "password": "Str0ngPass!", "password2": "Str0ngPass!", "phone": "+992900000000", "role": "client"}`

- Паролҳо бояд якхела бошанд, дарозӣ на кам аз 8 аломат.
- `password` ва `password2` танҳо барои навиштан, дар ҷавоб нестанд.
- Паролро бо `create_user` нигоҳ дор, вагарна он кушода навишта мешавад ва воридшавӣ кор намекунад.
- Барои нақши `master` дарҳол `MasterProfile` соз.
- Ҷавоб 201.

### Воридшавӣ, навсозӣ, баромадан

- Барои воридшавӣ ва навсозӣ view-ҳои тайёри SimpleJWT-ро истифода бар.
- Баромадан: бадана `{"refresh": "..."}`. Токени нодуруст ё истифодашуда 400 медиҳад. `access`-и кӯҳна то анҷоми мӯҳлаташ кор мекунад, ин муқаррарӣ аст.

### Профил

- GET `id`, `username`, `phone`, `role`, ном ва насабро нишон медиҳад; барои усто маълумоти `MasterProfile` низ.
- PATCH телефон, ном, насабро иваз мекунад; усто боз `bio`, таҷриба, суроғаро.
- `role` ва `username` иваз намешаванд.

### Ивази парол

Бадана: `old_password`, `new_password`. Пароли кӯҳнаро санҷ (`check_password`), нав на кам аз 8 аломат, бо `set_password` нигоҳ дор.

### Устоҳо

Танҳо корбароне, ки нақшашон `master` аст. `id`, ном, насаб, `username`, `bio`, таҷриба, суроғаро нишон деҳ. Телефон ва паролро нишон надеҳ. Ҷустуҷӯ аз рӯи `username`, ном ва суроға.

### Дӯстдоштаҳо

- `client` аз токен гирифта мешавад.
- Танҳо усторо илова кардан мумкин аст, ва танҳо як бор (вагарна 400).
- Мизоҷ танҳо аз они худро мебинад ва нест мекунад.

## 6. Тартиб ва Git

| Кай | Вазифа | Шоха |
|---|---|---|
| 27, то 12:00 | майдонҳои `User`, бақайдгирӣ, воридшавӣ | `feature/auth` |
| 27, рӯзона | профил, баромадан, парол | `feature/profile` |
| 27, бегоҳ | устоҳо, дӯстдоштаҳо | `feature/masters` |
| 28 | санҷиш якҷоя | — |

Вазифаи аввалро ҳарчи зудтар супор: бе `role` yoogen ҳуқуқҳоро санҷида наметавонад.

**1. Оғози вазифа:**

```bash
git switch main
git pull
python manage.py migrate
git switch -c feature/auth
```

**2. Код менависӣ, дар Postman месанҷӣ, баъд мефиристӣ:**

```bash
python manage.py makemigrations accounts
python manage.py migrate
git status
git add .
git commit -m "Add registration and login"
git fetch origin
git merge origin/main
git push -u origin feature/auth
```

Барои вазифаҳои дигар номи шоха ва матни commit-ро иваз кун. Дар `git status` набояд `.env`, `db.sqlite3`, `venv` бошанд. Агар муҳаррир кушода шавад: дар nano Ctrl+O, Enter, Ctrl+X; дар vim `:wq`.

**3.** Дар GitHub: Compare & pull request → Create pull request → yoogen-ро хабар кун. Ӯ месанҷад ва Merge-ро пахш мекунад.

**4. Баъди merge:**

```bash
git switch main
git pull
git branch -d feature/auth
```

Мустақиман ба `main` push накун. Файлҳои умумиро (`settings.py`, `server/urls.py`, `requirements.txt`) танҳо баъди маслиҳат бо yoogen тағйир деҳ.

**Конфликт:** файлҳои дар `git status` нишондодашударо кушо, бо yoogen коди лозимаро интихоб кунед, `<<<<<<<`, `=======`, `>>>>>>>`-ро нест кунед, баъд `git add .` ва `git commit`. Бекор кардани merge: `git merge --abort`.

## 7. Санҷиш

- [ ] Бақайдгирии мизоҷ ва усто.
- [ ] Телефони такрорӣ ё паролҳои гуногун 400 медиҳанд.
- [ ] Воридшавӣ токенҳо медиҳад, `me` бе токен 401 медиҳад.
- [ ] `role` бо PATCH иваз намешавад.
- [ ] Баъди баромадан `refresh` кор намекунад.
- [ ] Баъди ивазкунӣ пароли кӯҳна мувофиқ намеояд.
- [ ] Дар рӯйхати устоҳо мизоҷон нестанд.
- [ ] Як усторо ду бор ба дӯстдоштаҳо илова кардан мумкин нест.

### Чӣ тавр дар Postman санҷидан

1. `python manage.py runserver`-ро оғоз кун. Суроға: `http://127.0.0.1:8000/api/auth/register/` (слэш дар охир ҳатмист).
2. POST → Body → raw → JSON, намунаи баданаро аз қисми 5 гузор.
3. Ба `/api/auth/login/` бо `username` ва `password` POST фирист, `access`-ро нусха гир.
4. Дар дархости ҳифзшуда: Authorization → Bearer Token → `access`-ро гузор.
