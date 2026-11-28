## Практическая работа №10 "Docker Compose"

Данный репозиторий представляет собой docker-compose конфигурацию, которая включает три Docker-образа: два Python-приложения (сервера) и балансировщик нагрузки на основе nginx.

### Назначение системы:

Балансировщик nginx выполняет терминацию SSL-соединений

Перенаправляет зашифрованный трафик на внутренние веб-серверы

### Цель работы:

После перехода по адресу https://localhost и подтверждения самоподписанного сертификата, вы должны увидеть [страницу с приветствием](output.png). При многократном обновлении страницы контент должен поочередно возвращаться то от app1, то от app2, демонстрируя работу балансировщика нагрузки.

### Задача:

В текущей конфигурации содержит большое количество ошибок (разного уровня сложности). Ваша задача - провести детальный анализ, выявить и исправить все проблемы в системе. Найденные проблемы и их исправления отразить в итоговом отчете и комментариях в коде конфигурации.

#### Как сдавать работу (важно): 
* Форк репозитория делать не нужно. Склонируйте свой репозиторий командой git clone и работайте в нём.
* Pull Requests в этом задании не используются и отключены. Создавать PR не нужно — и не получится.
* Проверка выполняется преподавателем напрямую в вашем репозитории (через веб-интерфейс или git clone), поэтому убедитесь, что все изменения закоммичены и отправлены (git push) до дедлайна.
* Итоговый отчёт оформите в файле REPORT.md в корне репозитория, а также отразите исправления в комментариях к коду.
* После выполнения задания пришлите ссылку на ваш репозиторий преподавателю в Telegram.

### Развёртывание в Yandex Serverless Containers

`app1` и `app2` развёрнуты отдельно; локальный nginx распределяет запросы между их HTTPS-адресами:

* app1: https://bba53qt7932fq45pbraf.containers.yandexcloud.net/
* app2: https://bba37gk87toh5nmau3pl.containers.yandexcloud.net/

Это публичные учебные приложения, доступные без IAM-токена. Они возвращают только демонстрационную HTML-страницу. Ресурсы перечислены в `deploy/deployment.json`; ключей и токенов в этом файле нет.

У каждой ревизии 256 МБ RAM, 1 vCPU с долей 20%, concurrency 2, таймаут 15 секунд и лимит один экземпляр на зону. Подготовленные экземпляры отключены (`min-instances=0`). Хранение облачных логов отключено; локальные логи nginx доступны через Compose. Образы хранятся в Container Registry и тарифицируются отдельно от бесплатной квоты выполнения.

Запуск локального nginx через Podman, из корня этого репозитория:

```bash
python3 deploy/configure-nginx.py
podman compose --project-name docker-lab10-cloud \
  --env-file deploy/generated/cloud.env \
  --file docker-compose.serverless.yml up -d
```

Откройте **https://localhost:8443/**. Порт 8443 используется потому, что rootless Podman на этой машине не может публиковать порты ниже 1024. Сертификат локальный самоподписанный с SAN `localhost`; браузер попросит подтвердить доверие. Соединения nginx с Yandex Cloud проверяют сертификаты и передают правильные Host и SNI.

Проверка без отключения проверки TLS:

```bash
curl --cacert deploy/generated/certs/localhost.crt https://localhost:8443/
podman compose --project-name docker-lab10-cloud \
  --env-file deploy/generated/cloud.env \
  --file docker-compose.serverless.yml logs --tail 20 nginx
```

После нескольких вызовов должны появляться оба ответа: `Hello World from app1!` и `Hello World from app2!`. Состояние round-robin общее для nginx workers. Внутренние loopback-прокси нужны, поскольку два облачных имени могут разрешаться в один IP: Host и SNI должны соответствовать выбранному приложению. DNS-адреса облачных endpoints разрешаются при запуске nginx; после их изменения nginx нужно перезапустить.

Остановить локальный nginx:

```bash
podman compose --project-name docker-lab10-cloud \
  --env-file deploy/generated/cloud.env \
  --file docker-compose.serverless.yml down
```

Остановка nginx не удаляет приложения и образы из облака. После завершения работы ресурсы можно удалить следующими командами **из нужного каталога Yandex Cloud**:

```bash
yc serverless container delete bba53qt7932fq45pbraf
yc serverless container delete bba37gk87toh5nmau3pl
yc container image delete crpbc8bhjci4nqs772dv
yc container image delete crp0cbqcprfrvcl500r6
yc container registry delete crp1qjfb9u5gei5vta59
yc iam service-account delete ajeqqcbq2brs6lvga0v8
```

### Полностью локальный вариант

Обычный `docker-compose.yml` запускает все три сервиса локально. Cloud endpoints в этом режиме не используются:

```bash
python3 deploy/configure-nginx.py --local-only
podman compose --project-name docker-lab10-local up --build -d
```

Адрес также `https://localhost:8443/`; перед запуском остановите cloud-backed nginx или задайте другой порт: `HTTPS_PORT=18443 podman compose --project-name docker-lab10-local up --build -d`.

Образы приложений собираются из корня репозитория:

```bash
podman build -f app1/Dockerfile -t localhost/lab10-app1 .
podman build -f app2/Dockerfile -t localhost/lab10-app2 .
uv run --no-project --python 3.12 --with Flask==3.1.3 --with Werkzeug==3.1.9 \
  python -m unittest discover -s tests -v
```

В образах включён `storage/index.html`, приложения слушают `PORT` (по умолчанию 8080) и запускаются через Gunicorn от пользователя `www`. Отладчик Flask отключён. В локальном Compose nginx ждёт успешной проверки здоровья обоих приложений.
