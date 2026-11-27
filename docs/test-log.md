# Журнал работ и испытаний стенда LAB-01

Время местное (Europe/Moscow). Скриншоты — в `docs/screenshots/`.
Все опыты выполнены на ВМ LAB-01 27.11.2026 (опыты 1–2 — 25.11.2026) и подтверждены снимками.

## Ход работ

| № | Работа | Результат | Снимок |
|---|---|---|---|
| 1 | ВМ LAB-01 (РЕД ОС 8), Docker, Compose, Git, sqlite3 | выполнено, 27.11.2026 18:13:15: РЕД ОС 8.0.3, Docker 29.7.2, Compose 5.3.1, SQLite 3.40.0, Git 2.53.0, Prometheus 3.11.3 | `21-versions.png` |
| 2 | `compose.yml`: nodered, ctrl, storage | выполнено: `docker compose config` — CONFIG_OK; ctrl, nodered (healthy), storage (healthy) Up; службы prometheus и grafana-server `active` | `22-compose-config-ps.png` |
| 3 | SQLite создана вручную по `db/schema.sql` | выполнено: `quick_check` = ok, `COUNT` HUM-01 4837, TEMP-01 4797, FAN-01 4820 (27.11.2026). `.tables` (actuator_events, measurements) и `.schema` соответствуют заданию | `25-sqlite-tables-schema.png`, `04-sql-counts-quick-check.png`, `23-checks-sql-latest.png`, `24-checks-sql-counts-health.png` |
| 4 | Потоки Node-RED (TEMP, HUM, FAN) | выполнено: CTRL и storage отвечают, запись идёт | `02-nodered-first-posts.png` |
| 5 | Prometheus и Grafana как системные службы | выполнено: обе службы `active`, 25.11.2026 23:13 | `14-monitoring-packages-installed.png`, `15-monitoring-services-active.png` |

## Испытания

### 1. Штатный режим
- **Ожидание:** TEMP и HUM поступают раз в 5 с; в SQLite есть новые строки TEMP-01, HUM-01 и FAN-01.
- **Факт:** история пустая до запуска потока (22:40); после запуска за ~50 с накопилось 33 записи; последние TEMP=25 °C, HUM=45 %, FAN=OFF; `COUNT` по устройствам 31/31/31, `quick_check`: ok (22:50).
- **Снимки:** `01-history-page-empty.png`, `02-nodered-first-posts.png`, `03-history-live-33-records.png`, `04-sql-counts-quick-check.png`.
- **Статус:** выполнено.

### 2. Порог FAN
| Температура | Ожидание | Факт | Время | Снимки |
|---|---|---|---|---|
| 29 °C | OFF | OFF в CTRL и SQLite | 25.11.2026 22:53:48 | `05`, `06` |
| 30 °C | ON | ON в CTRL и SQLite | 25.11.2026 22:55:58 | `07`, `08` |
| 31 °C | ON | ON в CTRL и SQLite | 25.11.2026 22:57:04 | `09`, `10` |
| 29 °C (возврат) | OFF | OFF в CTRL и SQLite, по 131 записи на устройство | 25.11.2026 22:58:58 | `11`, `12` |

**Статус:** выполнено. Значения вернулись к 25 °C: `13-normal-temp-25-ctrl-debug.png` (23:05:14).

### 3. Изменение значения
- **Ожидание:** после Deploy новое значение видно в CTRL, SQLite и Grafana за 10–15 с.
- **Факт:** значение TEMP-01 изменено с 25 на 35 °C, Deploy. К 18:16:28 (27.11.2026) CTRL показывает `office_temperature_celsius` = 35 и `office_fan_on` = 1; в SQLite три последние записи TEMP-01 = 35.0, события FAN-01 = ON, mode auto; в Grafana на графике скачок с 25 до 35, FAN = ON, возраст TEMP-01 1.82 с, CTRL = UP (часы на экране 18:16).
- **Возврат:** после обратной замены на 25 и Deploy в 18:17:36 CTRL показывает 25 и `office_fan_on` = 0.
- **Снимки:** `26-value-35-console.png`, `27-value-35-grafana.png`, `28-value-return-25-console.png`.
- **Статус:** выполнено.

### 4. Потеря TEMP
- **Ожидание:** при отключении только повтора TEMP возраст растёт, правило переходит в Alerting; HUM и CTRL работают, `up` = 1; после восстановления правило возвращается в Normal.
- **Факт 27.11.2026:** в 18:18 правило Normal (возраст TEMP около 1–5 с, интервал оценки 10 с, Pending 0 с, получатель уведомлений — контактный адрес «почта»). После отключения повтора TEMP правило перешло в Alerting, экземпляр создан в 18:19:10 (`sensor_id` TEMP-01, `job` office-controller); в списке правил с фильтром `contactPoint:"почта"` оно в состоянии Firing.
- **Снимки:** `29-alert-normal-before.png`, `30-alert-instance-firing.png`, `31-alert-rules-contact-point-pochta.png`; раньше (25.11): `19-alert-firing-temp-missing.png`, `20-temp-disabled-hum-running.png`.
- **Восстановление (27.11.2026, около 18:20–18:21):** после возврата повтора 5 с возраст TEMP на графике правила упал примерно со 100 с до 5 с, правило вернулось в Normal; в списке правил (фильтр «почта») оно с зелёной отметкой Normal; на панели в 18:21 возраст TEMP-01 = 4.93 с, FAN = OFF, CTRL = UP, HUM-01 непрерывно обновляется, температура вернулась к 25 °C.
- **Снимки:** `32-dashboard-after-recovery.png`, `33-alert-rules-normal-after.png`, `34-alert-normal-age-graph.png`. На `34` видно порог 20 с и рост возраста с ~18:19 до пика около 100 с.
- **Статус:** Alerting → Normal выполнено.
- **Письмо по правилу:** получено письмо Grafana «Умное помещение › Нет показаний TEMP более 20 секунд», статус Firing, значения A=20.67 (возраст TEMP в момент срабатывания) и C=1, метки `sensor_id=TEMP-01`, `job=office-controller`. Письмо отправлено при срабатывании правила (в нём указано, что показание наблюдалось за 30 с до доставки) и не обновляется после восстановления: оно отражает момент Firing. Состояние самого правила в Grafana в 18:25 — Normal, экземпляр Normal создан 18:20:40 (`36-alert-instance-normal.png`).
- **Снимки:** `35-email-firing.png` (скриншот письма на телефоне), `36-alert-instance-normal.png`.
- **Письмо Resolved:** после возврата в Normal пришло второе письмо «1 resolved instances», статус Resolved, значения A=4.70 (возраст TEMP) и C=0 (`40-email-resolved.png`). Итог: письма Grafana получены и при срабатывании, и при восстановлении.
- **Статус опыта 4:** выполнено полностью.

### 5. Сохранность
- **Ожидание:** после `docker compose up -d --force-recreate` потоки и история остаются, отправка возобновляется.
- **Факт (27.11.2026):** перед пересозданием в 18:26:20 — HUM-01 4986, TEMP-01 4926 записей. Выполнено `docker compose up -d --force-recreate`: ctrl, nodered и storage пересозданы (Started, Up 3/3, у nodered и storage «health: starting»). Через 30 с, в 18:27:02: HUM-01 4992, TEMP-01 4932. Ранее накопленные записи на месте, отправка возобновилась (+6 записей по каждому датчику).
- **Снимки:** `37-recreate-before.png`, `38-recreate-after-counts.png`.
- **Node-RED после пересоздания (18:27):** поток «Умное помещение» на месте, в Debug с 18:27:28 приходят ответы CTRL (`status: ok`) и storage (`status: stored`, id 9933–9936 и далее) (`39-nodered-after-recreate.png`).
- **История после пересоздания (18:28–18:29):** страница http://127.0.0.1:8081 показывает «Всего записей в БД: 14911», последние значения HUM-01 45 %, TEMP-01 25 C, FAN-01 OFF (18:28:25–26), график HUM-01 за период 18:12–18:28 без разрывов (`41-history-after-recreate.png`). В первые секунды после запуска контейнеров страница показывала «Сервис вернул ошибку»: storage ещё находился в состоянии «health: starting»; через некоторое время страница открылась нормально.
- **Статус контейнеров (18:30:59):** `docker compose ps` — ctrl, nodered (healthy), storage (healthy), Up 4 минуты; версия Grafana 13.3.0 (`42-compose-healthy-grafana-version.png`).
- **Статус:** выполнено: потоки и история сохранены, отправка возобновилась.

### Проверка 27.11.2026 18:13
Стенд работает около 44 часов; `/health` CTRL: `status ok, version 3`, `/health` storage: `status ok, storage sqlite, version 2`. Последние записи TEMP-01 = 25.0 °C, HUM-01 = 45.0 %, FAN-01 = OFF (`23-checks-sql-latest.png`, `24-checks-sql-counts-health.png`).

## Что не подтверждено снимками
- Опыт «Изменение значения»: нет снимка «до»; на графике Grafana до изменения температура ровно 25 °C. Время Deploy не записано.
- Опыт «Потеря TEMP»: нет отдельного снимка панели во время потери; работа HUM подтверждена непрерывным графиком влажности на `32-dashboard-after-recovery.png`.
- Время начала отключения TEMP и Deploy возврата не записано; моменты видны по Firing 18:19:10, Normal 18:20:40 и графику возраста.
- Опыты 1–2 (25.11) подтверждены ранними снимками; их время взято из прежнего журнала.

## Состояние стенда после испытаний
Период повтора TEMP и HUM — 5 с, температура 25 °C, влажность 45 %, вентилятор OFF (по состоянию на 27.11.2026, 18:28: `41-history-after-recreate.png`).

## Дополнительные снимки
`14-monitoring-packages-installed.png`, `15-monitoring-services-active.png`, `16-prometheus-target-up.png`, `17-grafana-prometheus-connected.png`, `18-grafana-dashboard-live.png`, `32`–`34` (правило и панель после восстановления).
