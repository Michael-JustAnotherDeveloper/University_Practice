# Bare-metal деплой

Ниже `<PROJECT_DIR>` — абсолютный путь к корню репозитория, а `<USER>` — системный пользователь, под которым работает backend. Перед выполнением команд замените оба placeholder на свои значения.

Требования: Linux с systemd, Node.js 22+, npm, nginx, Python 3 и подготовленное окружение backend. Docker не используется.

## 1. Соберите frontend

```bash
cd <PROJECT_DIR>/frontend
npm ci
npm run build
```

Готовые файлы появятся в `frontend/dist/`.

## 2. Опубликуйте статику

```bash
sudo mkdir -p /var/www/platform
sudo rsync -a --delete <PROJECT_DIR>/frontend/dist/ /var/www/platform/
```

Корень статики совпадает с `root` в `nginx.conf`: `/var/www/platform`.

## 3. Запустите backend через systemd

Убедитесь, что виртуальное окружение `<PROJECT_DIR>/backend/venv` содержит зависимости проекта. Конфигурация backend должна задавать адрес `127.0.0.1` и порт `8000`.

Создайте файл `/etc/systemd/system/platform-backend.service`:

```ini
[Unit]
Description=University platform backend
After=network.target

[Service]
Type=simple
User=<USER>
WorkingDirectory=<PROJECT_DIR>/backend
Environment=PYTHONUNBUFFERED=1
ExecStart=<PROJECT_DIR>/backend/venv/bin/python src/main.py
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Запустите сервис и проверьте его:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now platform-backend.service
sudo systemctl status platform-backend.service
curl --fail http://127.0.0.1:8000/api/public/profile
```

## 4. Настройте nginx

```bash
sudo cp <PROJECT_DIR>/frontend/nginx.conf /etc/nginx/sites-available/platform
sudo ln -s /etc/nginx/sites-available/platform /etc/nginx/sites-enabled/platform
```

Если включена стандартная конфигурация с тем же `default_server`, отключите её:

```bash
sudo rm -f /etc/nginx/sites-enabled/default
```

Проверьте конфигурацию и примените её:

```bash
sudo nginx -t
sudo systemctl reload nginx
```

`proxy_pass` указан без URI и завершающего `/`, поэтому nginx передаёт backend исходный путь `/api/...` без изменений.

## 5. Проверьте результат

```bash
curl -I http://127.0.0.1/
curl -I http://127.0.0.1/articles/1
curl --fail http://127.0.0.1/api/public/profile
curl -I -H 'Accept-Encoding: gzip' http://127.0.0.1/assets/<ИМЯ_ФАЙЛА>.js
```

Ожидаемый результат:

- `/` отдаёт `index.html`;
- `/articles/1` также возвращает `index.html` благодаря SPA fallback;
- `/api/public/profile` возвращает ответ backend;
- ответы `index.html` содержат `Cache-Control: no-store`;
- при поддержке gzip ответ с JS-файлом содержит `Content-Encoding: gzip`.

Откройте сайт по адресу `http://<SERVER_IP>/` и проверьте прямые переходы на вложенные маршруты.

## Обновление frontend

```bash
cd <PROJECT_DIR>/frontend
npm ci
npm run build
sudo rsync -a --delete dist/ /var/www/platform/
sudo nginx -t
sudo systemctl reload nginx
```

Перезапуск backend после обновления только frontend не требуется.
