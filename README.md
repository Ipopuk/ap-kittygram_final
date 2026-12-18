# Финальный проект: Kittygram в контейнерах

Kittygram запускается в четырёх контейнерах: PostgreSQL, Django с Gunicorn,
сборка React и Nginx. База, статика и изображения сохраняются в отдельных
томах. Локальный адрес: http://localhost:8001/.

## Запуск и обновление

Скопируйте `.env.example` в `.env`, задайте случайные значения
`POSTGRES_PASSWORD` и `SECRET_KEY`. Остальные переменные описывают имя БД,
пользователя, адрес сервиса `db`, порт 5432, разрешённые локальные хосты
и режим DEBUG. Секреты не включаются в Git и Docker-образы.

```sh
docker compose up -d --build --wait
docker compose exec backend python manage.py test cats
docker compose run --rm --no-deps -e CI=true frontend npm test -- --watchAll=false
```

Миграции и collectstatic выполняются при старте бэкенда. Для остановки
используйте `docker compose stop`; тома при этом сохраняются.

Для CI нужны секреты репозитория `DOCKER_USERNAME` и `DOCKER_PASSWORD`
(токен Docker Hub с правом записи образов). Workflow проверяет Python-код,
запускает тесты Django и React; после успешных проверок push в main публикует
три образа. `kittygram_workflow.yml` — копия `.github/workflows/main.yml`.

После публикации образов:

```sh
docker compose stop
docker compose -f docker-compose.production.yml pull
docker compose -f docker-compose.production.yml up -d --wait
```

В production Compose используются опубликованные образы, сборка не нужна.
Обновляйте локальные контейнеры вручную после успешного workflow.

## Выполненные локальные проверки

Тест Django и тест React прошли, ruff не нашёл ошибок. Все 21 проверка
структуры, Compose и локальных приложений пройдена. Через API проверены
регистрация, вход, создание и редактирование котика, загрузка изображения,
его контрольная сумма и CSS админки. После перезапуска всех контейнеров
запись и изображение сохранились. Все три образа опубликованы в defridamn/kittygram_backend,
defridamn/kittygram_frontend и defridamn/kittygram_gateway. Запуск из
опубликованных образов и сетевые проверки Docker Hub прошли.
Секреты GitHub настроены; результаты workflow смотрите во вкладке Actions.

## Новый формат задания

- Taski работает на `http://localhost:8000/`, Kittygram — на `http://localhost:8001/`.
- У каждого проекта собственный gateway; публикуйте его порт только на
  `127.0.0.1`. Базу данных и backend на хост публиковать не нужно.
- В Django разрешите хосты `localhost` и `127.0.0.1`.
- GitHub Actions проверяет приложения, собирает и публикует три образа:
  `username/kittygram_backend`, `username/kittygram_frontend`,
  `username/kittygram_gateway`. После публикации обновите контейнеры локально.
- В `docker-compose.production.yml` используйте `image`, а не `build`.
- Домен, HTTPS, SSH-ключ, общий публичный IP, Telegram-уведомление о деплое
  и `EDU_PROVISIONING_ID` не требуются. Удалённый CD — только теория.

## Подготовка автотестов

Используйте Python 3.10 или новее. Из корня репозитория:

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install -r tests/requirements.txt
cp tests.yml.example tests.yml
```

В PowerShell активируйте окружение командой `.venv\Scripts\Activate.ps1`.
В `tests.yml` замените логины GitHub и Docker Hub на свои, оставьте локальные
адреса или укажите свои порты. Названия `kittygram_domain` и `taski_domain`
сохранены для совместимости, но теперь это локальные HTTP-адреса.
YAML-комментарии и кавычки поддерживаются. Данные доступа и секреты не нужны.

Скопируйте актуальный `.github/workflows/main.yml` в `kittygram_workflow.yml`.
Оба файла должны описывать один и тот же workflow.

## Три группы проверок

**Файлы и конфигурация, без запущенных приложений и без сети:**

```bash
python -m pytest -m "not local and not dockerhub"
```

Эту группу можно запускать в GitHub Actions. Она не заменяет тесты приложений.
Для тестов Django установите `backend/requirements.txt` и из `backend/`
запустите `python manage.py test`. Тесты фронтенда запускаются отдельно
командой `CI=true npm test -- --watchAll=false` из `frontend/` после `npm ci`.

**Работа запущенных приложений, на компьютере студента:**

```bash
python -m pytest -m local
```

Сначала запустите оба проекта в контейнерах, выполните миграции и collectstatic.
Проверяются фронтенды обоих проектов, JS и CSS админки Kittygram и его API.
Запускайте pytest в той же ОС, где доступны эти localhost-адреса.
В WSL/виртуальной машине localhost относится к этому окружению.
Облачный раннер GitHub Actions не видит контейнеры на вашем компьютере:
не запускайте там группу `local` без отдельного развёртывания приложений на раннере.

**Публичные репозитории Docker Hub, после публикации образов:**

```bash
python -m pytest -m dockerhub
```

Эта проверка обращается к Docker Hub через интернет. Не запускайте её до
первой публикации образов. Сетевая ошибка или лимит Docker Hub не означает
ошибку локального приложения: проверьте сообщение и повторите позже.

**Полная проверка:** `python -m pytest` — запускает все три группы, ничего
не пропускает автоматически. Для неё нужны готовые файлы, оба работающих
локальных проекта и опубликованные образы. Пустой стартовый шаблон не должен
проходить эти проверки до выполнения задания.

## Что проверить вручную

Регистрация, вход, создание и редактирование котика, загрузка картинки;
сохранность данных и медиа после `docker compose -f docker-compose.production.yml restart`;
обновление из опубликованных образов. Не удаляйте volumes при проверке сохранности.
В README своего решения опишите переменные окружения без значений секретов,
команды запуска и обновления, локальные адреса и результаты проверки.
Автотесты не подтверждают сохранность данных, сборку образов и успешность
GitHub Actions: эти результаты нужно проверить отдельно.
