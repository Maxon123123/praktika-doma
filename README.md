# Умное помещение на одной виртуальной машине (LAB-01)

ПМ03 «Участие в разработке приложений взаимодействия с интеллектуальными интегрированными системами». Индивидуальная практика.

Сокращённый стенд умного помещения на одной ВМ РЕД ОС 8 (VirtualBox, NAT): два виртуальных датчика, автоматическое управление вентилятором, хранение показаний в SQLite, мониторинг и оповещение.

## Назначение компонентов

| Компонент | Где работает | Назначение |
|---|---|---|
| Node-RED | контейнер `nodered` | Каждые 5 с формирует TEMP-01 (температура серверной) и HUM-01 (влажность рабочей зоны), по температуре выбирает состояние FAN-01 и отправляет данные по HTTP |
| CTRL (`ctrl/receiver.js`) | контейнер `ctrl` | Принимает показания и состояние FAN, отдаёт метрики Prometheus на `/metrics` |
| Storage (`db/server.py`) | контейнер `storage` | Принимает те же данные, записывает их в SQLite, показывает историю в браузере |
| SQLite (`db/data/telemetry.sqlite3`) | файл на ВМ | Хранилище. Файл и таблицы создаются вручную по `db/schema.sql` |
| Prometheus | системная служба РЕД ОС | Каждые 5 с собирает метрики CTRL (job `office-controller`) |
| Grafana | системная служба РЕД ОС | Панель (температура, влажность, FAN, возраст TEMP, `up`) и правило оповещения |

## Схема

```
Node-RED (TEMP-01, HUM-01, правило FAN-01)
   |-- POST /api/readings, /api/actuators --> CTRL :8080 --/metrics--> Prometheus :9090 --> Grafana :3000
   '-- POST /api/readings, /api/actuators --> storage :8081 --> SQLite (db/data)
```

Правило FAN-01: температура ниже 30 °C — OFF, 30 °C и выше — ON (режим `auto`). Состояние вычисляется из TEMP-01, ручного режима нет.

## Адреса (в браузере внутри ВМ)

| Компонент | Адрес | Из Node-RED |
|---|---|---|
| Node-RED | http://127.0.0.1:1880 | — |
| CTRL | http://127.0.0.1:8080/health, `/metrics` | http://ctrl:8080 |
| История SQLite | http://127.0.0.1:8081 | http://storage:8081 |
| Prometheus | http://127.0.0.1:9090 | — |
| Grafana | http://127.0.0.1:3000 | — |

Внутри контейнера `127.0.0.1` — это сам контейнер, поэтому соседние сервисы указаны по именам `ctrl` и `storage`.

## Версии

РЕД ОС 8.0.3 (DESKTOP), Docker 29.7.2, Docker Compose 5.3.1, образы `nodered/node-red:4.1`, `node:22-alpine`, `python:3.13-alpine`, SQLite 3.40.0, Prometheus 3.11.3, Git 2.53.0, Grafana 13.3.0.

## Структура репозитория

```
compose.yml                      общий запуск nodered, ctrl, storage
prometheus.yml                   настройка Prometheus
ctrl/receiver.js                 сервис CTRL (из раздаточных материалов)
db/server.py                     сервис storage (из раздаточных материалов)
db/index.html                    страница истории
db/inspect_db.py                 просмотр содержимого базы
db/schema.sql                    создание таблиц SQLite (написан вручную)
db/checks.sql                    проверочные запросы
db/data/                         рабочая база (в Git не входит)
iot/flows.json                   потоки Node-RED
grafana/dashboard.json           экспорт панели Grafana
grafana/office-alert-rule.yaml   экспорт правила Grafana (без секретов)
examples/                        примеры сообщений
docs/customer-guide.md           краткая инструкция заказчику
docs/test-log.md                 журнал работ и испытаний
docs/screenshots/                скриншоты
docs/presentation-outline.md     план презентации (5 слайдов)
docs/speech.md                   текст выступления (3–4 минуты)
docs/Умное_помещение_LAB-01.pptx презентация
docs/extra/                      дополнительные материалы (простое объяснение, сценарий видео)
```

## Порядок запуска

1. Создать базу и таблицы вручную (storage сам базу не создаёт):

   ```sh
   mkdir -p db/data
   sqlite3 db/data/telemetry.sqlite3
   ```

   В консоли sqlite3 по одной строке: `.read db/schema.sql`, `.tables`, `.schema`, `PRAGMA quick_check;` (ответ `ok`), `.quit`.

2. Запустить контейнеры из корня проекта:

   ```sh
   docker compose config
   docker compose up -d
   docker compose ps
   ```

3. Открыть Node-RED (http://127.0.0.1:1880), меню → Import → `iot/flows.json` → Deploy.

4. Prometheus и Grafana — системные службы:

   ```sh
   sudo cp prometheus.yml /etc/prometheus/prometheus.yml
   sudo systemctl enable --now prometheus grafana-server
   systemctl is-active prometheus grafana-server
   ```

5. В Grafana: источник данных Prometheus `http://127.0.0.1:9090`, импорт `grafana/dashboard.json`. Правило: Alerting → Alert rules → Import (`grafana/office-alert-rule.yaml`) либо вручную: запрос `office_sensor_age_seconds{sensor_id="TEMP-01"}`, условие «больше 20», оценка каждые 10 с, Pending 0 с.

6. Оповещение по почте: в Grafana создать Contact point типа Email и в Notification policies направить на него правила. SMTP-параметры задаются в настройках Grafana (`grafana.ini`, раздел `[smtp]`) и в Git не входят. Если SMTP недоступен, оповещение всё равно видно в Alerting, а причина фиксируется в журнале.

## Проверка

```sh
curl http://127.0.0.1:8080/health
curl http://127.0.0.1:8081/health
curl -s http://127.0.0.1:8080/metrics | grep -E '^office_'
sqlite3 -readonly -header -column db/data/telemetry.sqlite3 < db/checks.sql
docker compose exec storage python inspect_db.py
```

- http://127.0.0.1:9090/targets — цель `office-controller` в статусе UP.
- http://127.0.0.1:8081 — свежие записи TEMP-01, HUM-01, FAN-01.
- Grafana — панель «Умное помещение LAB-01», правило в состоянии Normal.

## Остановка и перезапуск

```sh
docker compose down                      # остановить, данные остаются
docker compose up -d                     # запустить снова
docker compose up -d --force-recreate    # пересоздать контейнеры без потери данных
```

Не использовать `docker compose down -v`: флаг `-v` удаляет том Node-RED вместе с потоками.

## Документация

- [Краткая инструкция заказчику](docs/customer-guide.md)
- [Журнал работ и испытаний](docs/test-log.md)
- [План презентации](docs/presentation-outline.md) и [текст выступления](docs/speech.md)

## Безопасность

В репозиторий не включены: рабочая база SQLite, каталоги данных контейнеров, `flows_cred.json`, пароли и SMTP-секреты (см. `.gitignore`).
