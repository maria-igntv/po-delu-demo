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

## Демо на Streamlit Community Cloud

В форме Streamlit выберите репозиторий `maria-igntv/po-delu-demo`, ветку `main` и путь `po_delu/streamlit_demo/app.py`. В **Advanced settings** выберите Python 3.11 и оставьте **Secrets** пустым. Это отдельный интерфейс Streamlit с общим движком проверки и экспорта. [Инструкция по развёртыванию](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)
