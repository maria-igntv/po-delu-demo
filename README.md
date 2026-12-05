# neuroslopper

Веб-редактор русскоязычных текстов и документов. Загруженные Word, PDF, PowerPoint и HTML открываются в предпросмотре. В черновике видны найденные формулировки и предложенные замены. Принятые правки можно сохранить в копии исходного формата.

[Открыть веб-редактор на Streamlit](https://neuroslopper.streamlit.app/)

## Поддерживаемые форматы

Для загрузки подходят только файлы `.docx`, `.pdf`, `.pptx`, `.html`, `.htm`, `.md` и `.txt` размером до 10 МБ.

PDF с выделяемым текстом проверяется сразу. Если весь PDF состоит из изображений и в нём одна или две страницы, нажмите **«Распознать и проверить»**. Редактор перенесёт распознанный текст в черновик и проверит его локальными правилами. Готовый текст можно скачать в TXT. Для более длинных сканов разделите PDF на части либо заранее добавьте текстовый слой.

В `Razbor_lichnykh_proektov_slayd_04.pdf` одна страница с изображением. Для него подходит режим распознавания скана.

[Два тестовых PDF и шаги проверки](https://github.com/Schaft-s/Neurosloper/blob/improve/editorial-quality/README.md#проверка-pdf-на-опубликованном-сервисе)

## Распознавание сканов PDF

Загрузите PDF из изображений на одну или две страницы и нажмите **«Распознать и проверить»**. Tesseract распознает русский и английский текст на сервере. Редактор откроет его в черновике и проверит локальными правилами. Результат можно скачать как TXT. PDF с текстовым слоем проверяется как обычно. В смешанном PDF проверяются страницы с текстовым слоем.

Для локального запуска нужен Tesseract в `PATH`. Команда `tesseract --list-langs` должна показать `rus` и `eng`.

- macOS: `brew install tesseract tesseract-lang`
- Debian и Ubuntu: `sudo apt-get install tesseract-ocr tesseract-ocr-rus tesseract-ocr-eng`

Docker устанавливает эти пакеты при сборке. Для Streamlit Community Cloud добавьте их в `packages.txt` репозитория развёртывания.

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

Streamlit запускает исходный веб-редактор из этого репозитория. При первом открытии страницы на сервере подключается `web:app`, затем браузер открывает `editor/` с тем же интерфейсом, что при запуске на порту 8000. Точка входа рассчитана на Streamlit 1.53.1.

1. Войдите в Streamlit через GitHub под аккаунтом `maria-igntv`. [Streamlit Community Cloud](https://share.streamlit.io/)
2. Укажите репозиторий `maria-igntv/po-delu-demo`, ветку `main` и путь `po_delu/streamlit_demo/app.py`.
3. В **Advanced settings** выберите **Python 3.11**. Для локальных правил поле **Secrets** можно оставить пустым. Нажмите **Deploy**. [Инструкция по развёртыванию](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/deploy)
4. Для уже созданного приложения с этим репозиторием, веткой и путём откройте его после обновления. Если виден прежний экран, выберите **Reboot** в списке приложений Streamlit.
5. Откройте «Примеры файлов» и выберите «Приёмка оборудования» (Word) или «Временный вход» (PDF). Нажмите «Найти шаблонные формулировки», отметьте «Принять правки» и скачайте файл. В галерее также есть HTML, Markdown, TXT и PowerPoint.

Для проверки через Streamlit на компьютере выполните команды из корня репозитория.

```bash
python3.11 -m venv .venv
.venv/bin/python -m pip install -r po_delu/streamlit_demo/requirements.txt
.venv/bin/python -m streamlit run po_delu/streamlit_demo/app.py --server.address 127.0.0.1
```

Откройте [редактор через Streamlit](http://127.0.0.1:8501/).

## Проверка с помощью моделей

Добавьте адрес согласованного OpenAI-совместимого API, ключ и точный идентификатор модели в **Settings → Secrets** в Streamlit. Для одной модели с поддержкой вызова инструментов используйте режим `baseline`. Ниже шаблон для OpenRouter. [Документация Streamlit о секретах](https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app/secrets-management)

```toml
LLM_BASE_URL = "https://openrouter.ai/api/v1"
LLM_API_KEY = "ключ из вашего аккаунта"
LLM_MODEL = "идентификатор модели у провайдера"
EDITOR_DETECTOR = "baseline"
```

Сохраните секреты и откройте редактор после перезапуска. Выберите **С помощью моделей** и подтвердите передачу этого черновика настроенному провайдеру. Для режимов `semantic` и `union` добавьте независимых судей в `EDITOR_JUDGES_JSON`.

В режиме `baseline` агент работает с документом через MCP. `read_blocks` читает исходник по блокам, `locate_finding` сверяет найденную цитату с оригиналом, `check_patch` проверяет предложенную замену. После модельной проверки откройте «Ход проверки», чтобы увидеть вызовы и ответы инструментов.
