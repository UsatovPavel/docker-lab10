# Практическая работа 10 — Docker Compose

Два приложения Flask возвращают `Hello World from app1!` и `Hello World from app2!`. nginx принимает HTTPS-запросы и распределяет их между приложениями по внутренней сети Compose. Ветка `docker-compose-final` содержит полностью локальное решение домашнего задания. Вариант с Yandex Serverless Containers находится в отдельной ветке `serverless-containers`.

```text
Браузер → HTTPS → nginx:443 → HTTP → app1:8080 / app2:8080
```

Перечень исходных ошибок, исправления и результаты проверок: [REPORT.md](REPORT.md).

## Запуск через Docker

Нужны Docker с Compose v2 и OpenSSL на компьютере. Все команды выполняются из корня репозитория.

```bash
sh nginx/generate-cert.sh
docker compose up --build -d
docker compose ps
```

Откройте **https://localhost/** и подтвердите доверие к учебному самоподписанному сертификату. При повторных запросах должны появляться ответы обоих приложений. Сертификат содержит SAN `localhost` и `127.0.0.1`; ключ генерируется локально, исключён из Git и подключён в контейнер только для чтения.

Если порт 443 занят, задайте другой порт при запуске:

```bash
HTTPS_PORT=8443 docker compose up --build -d
```

Тогда адрес — **https://localhost:8443/**. Тот же `HTTPS_PORT` следует указывать в последующих командах Compose для этого проекта.

## Запуск через rootless Podman

Нужны Podman, провайдер Compose и OpenSSL. На Linux включите пользовательский API-сокет Podman. Образы собираются командами Podman из корня репозитория:

```bash
sh nginx/generate-cert.sh
systemctl --user start podman.socket
podman build -f app1/Dockerfile -t localhost/docker-lab10-app1:local .
podman build -f app2/Dockerfile -t localhost/docker-lab10-app2:local .
podman build -t localhost/docker-lab10-nginx:local nginx
HTTPS_PORT=8443 podman compose -p docker-lab10 up -d --no-build --pull never
HTTPS_PORT=8443 podman compose -p docker-lab10 ps
```

Откройте **https://localhost:8443/**. Высокий порт позволяет работать без изменения системных ограничений на привилегированные порты. Внутри контейнеров приложения слушают 8080, nginx — 443.

## Проверка

Для Docker на стандартном порту:

```bash
curl --cacert nginx/certs/localhost.crt https://localhost/
docker compose exec nginx nginx -t
docker compose logs --tail 20
```

Для Podman замените адрес на `https://localhost:8443/`, а команды Compose начинайте с `HTTPS_PORT=8443 podman compose -p docker-lab10`.

Проверка 20 отдельных запросов для Podman:

```bash
for i in $(seq 1 20); do
  curl --silent --show-error --cacert nginx/certs/localhost.crt https://localhost:8443/
done
```

Запрос `/favicon.ico` обрабатывает сам nginx с ответом 204: он не меняет выбор приложения для главной страницы. Состояние round-robin разделяется между nginx workers через `zone`. При параллельных запросах или сбое одного приложения строгое чередование не является гарантией; проверяется доступность обоих приложений и распределение запросов.

Регрессионный тест главной страницы обоих приложений:

```bash
uv run --no-project --python 3.12 --with Flask==3.1.3 --with Werkzeug==3.1.9 python -m unittest discover -s tests -v
```

## Остановка

```bash
docker compose down
```

Для приведённого варианта Podman:

```bash
HTTPS_PORT=8443 podman compose -p docker-lab10 down
```

Исходное задание: [cloudmentio-course/docker-lab10](https://github.com/cloudmentio-course/docker-lab10). Для сдачи нужны изменения в собственном репозитории, комментарии к исправлениям и `REPORT.md`; pull request не требуется.
