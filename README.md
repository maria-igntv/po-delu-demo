# По делу

Веб-редактор русскоязычных текстов и документов. Загруженные Word, PDF, PowerPoint и HTML открываются в предпросмотре. В черновике видны найденные формулировки и предложенные замены. Принятые правки можно сохранить в копии исходного формата.

## Запуск веб-редактора

Выполните команды из корня репозитория.

```bash
cd po_delu
python3.11 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
PO_DELU_REQUIRE_MODEL_CONSENT=1 .venv/bin/python -m uvicorn web:app --host 127.0.0.1 --port 8000
```

Откройте [веб-редактор](http://127.0.0.1:8000/). Для предпросмотра Word и PowerPoint нужны LibreOffice Writer и Impress. Для работы с системными шрифтами PDF нужен Fontconfig.

## Размещение веб-редактора

На хостинге с поддержкой Docker используйте каталог `po_delu` как контекст сборки и Dockerfile из этого каталога. Веб-редактор слушает порт 8000. Для локальной проверки контейнера выполните команды из корня репозитория.

```bash
docker build -t po-delu po_delu
docker run --rm -p 127.0.0.1:8000:8000 -e PO_DELU_REQUIRE_MODEL_CONSENT=1 po-delu
```

## Размещение на Streamlit Community Cloud

Streamlit запускает исходный веб-редактор из этого репозитория. При первом открытии страницы на сервере подключается `web:app`, затем браузер перезагружает страницу в тот же интерфейс, что при запуске на порту 8000. Точка входа рассчитана на Streamlit 1.53.1.

1. Войдите в Streamlit через GitHub под аккаунтом `maria-igntv`. [Streamlit Community Cloud](https://share.streamlit.io/)
2. Укажите репозиторий `maria-igntv/po-delu-demo`, ветку `main` и путь `po_delu/streamlit_demo/app.py`.
3. В **Advanced settings** выберите **Python 3.11**. Для локальных правил поле **Secrets** можно оставить пустым. Нажмите **Deploy**. [Инструкция по развёртыванию](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)
4. Для уже созданного приложения с этим репозиторием, веткой и путём откройте его после обновления. Если виден прежний экран, выберите **Reboot** в списке приложений Streamlit.
5. Откройте «Примеры файлов» → «Проба упаковки». Просмотрите слайды, найдите шаблонную фразу, примите правку и скачайте презентацию.

Для проверки через Streamlit на компьютере выполните команды из корня репозитория.

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r po_delu/streamlit_demo/requirements.txt
.venv/bin/python -m streamlit run po_delu/streamlit_demo/app.py --server.address 127.0.0.1
```

Откройте [редактор через Streamlit](http://127.0.0.1:8501/).
