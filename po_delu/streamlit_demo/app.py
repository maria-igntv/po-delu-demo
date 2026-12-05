"""Serve the original editor on the Streamlit Community Cloud HTTP server."""

from concurrent.futures import Future
from hashlib import sha256
import os
from pathlib import Path
import re
import sys
from urllib.parse import urlsplit

import httpx
import streamlit as st
from streamlit.runtime import get_instance
from streamlit.runtime.scriptrunner import get_script_run_ctx
from tornado.web import HTTPError, RequestHandler

EDITOR_DIR = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(EDITOR_DIR))
os.environ["PO_DELU_REQUIRE_MODEL_CONSENT"] = "1"
from formats import LIMIT
from web import COOKIE, app


EDITOR_ROOT = "/editor"
EDITOR_ROUTES = (
    EDITOR_ROOT + r"/(?:editor\.(?:css|js)|"
    r"(?:examples|review|rewrite|preferences|export|document-preview|preview|personal-check|report)"
    r"(?:/[A-Za-z0-9_.-]+)*)?"
)
MOUNTED = "po_delu_editor_mounted"


def editor_version():
    digest = sha256(Path(__file__).read_bytes())
    for source in sorted(EDITOR_DIR.glob("*.py")):
        digest.update(source.name.encode())
        digest.update(sha256(source.read_bytes()).digest())
    return digest.hexdigest()


VERSION = editor_version()
EDITOR_ASSETS = {"/", "/editor.css", "/editor.js"}


class EditorHandler(RequestHandler):
    def check_xsrf_cookie(self):
        # Editor requests use the editor's own SameSite session cookie.
        origin = self.request.headers.get("Origin")
        host = self.request.host.casefold()
        forwarded = self.request.headers.get("X-Forwarded-Host", "").split(",")[0].strip().casefold()
        if self.request.headers.get("Sec-Fetch-Site") == "cross-site":
            raise HTTPError(403)
        if origin:
            try:
                address = urlsplit(origin)
            except ValueError as error:
                raise HTTPError(403) from error
            if address.scheme not in {"http", "https"} or address.netloc.casefold() not in {host, forwarded}:
                raise HTTPError(403)

    async def forward(self):
        method = self.request.method
        if method not in {"GET", "HEAD"} and not self.settings.get("xsrf_cookies"):
            self.check_xsrf_cookie()
        if len(self.request.body) > LIMIT + 256 * 1024:
            self.set_status(413)
            self.finish({"detail": "Лимит файла 10 МБ."})
            return

        path = self.request.path.removeprefix(EDITOR_ROOT)
        headers = {}
        cookies = {}
        request_body = b""
        if path not in EDITOR_ASSETS:
            if method != "POST":
                raise HTTPError(405)
            # The Cloud proxy can drop app cookies and custom request headers.
            browser = self.get_body_argument("browser", "")
            method = self.get_body_argument("method", "")
            if not re.fullmatch(r"[A-Za-z0-9_-]{43}", browser) or method not in {"GET", "POST", "DELETE"}:
                raise HTTPError(400)
            cookies[COOKIE] = browser
            if payload := self.request.files.get("payload"):
                request_body = payload[0].body
                headers["Content-Type"] = self.get_body_argument("content_type", "")

        secure = self.request.protocol == "https" or self.request.headers.get(
            "X-Forwarded-Proto", ""
        ).split(",")[0].strip() == "https"
        async with httpx.AsyncClient(
            base_url="https://editor.internal" if secure else "http://editor.internal",
            transport=httpx.ASGITransport(app=app, raise_app_exceptions=False),
            cookies=cookies,
        ) as client:
            response = await client.request(
                "GET" if method == "HEAD" else method,
                path,
                content=request_body,
                headers=headers,
            )
        editor_home = self.request.path == EDITOR_ROOT + "/" and response.is_success
        body = response.content
        if editor_home:
            body = body.replace(b"<body ", b'<body data-cloud-editor="form" ', 1)
        self.set_status(response.status_code)
        for name, value in response.headers.multi_items():
            if name in {"connection", "content-encoding", "content-length", "transfer-encoding"}:
                continue
            if name == "content-security-policy" and editor_home:
                value = value.replace("frame-ancestors 'none'", "frame-ancestors 'self'")
                value = value.replace("img-src 'self' blob:", "img-src 'self' blob: data:")
                value += "; style-src 'self' 'unsafe-inline'; font-src 'self' data:"
            if name != "set-cookie":
                self.set_header(name, value)
        self.finish(body)

    get = head = post = delete = forward


def mount_editor():
    runtime = get_instance()
    context = get_script_run_ctx()
    client = runtime.get_client(context.session_id) if context else None
    # Streamlit's script health check runs outside the browser session manager.
    if client is None:
        return False
    if not isinstance(client, RequestHandler):
        raise RuntimeError("Редактору нужен сервер Tornado в Streamlit 1.53.1.")
    application = client.application
    done = Future()

    def mount():
        try:
            previous = application.settings.get(MOUNTED)
            if not isinstance(previous, tuple) or previous[0] != VERSION:
                # Replace our earlier route on a source update without disturbing the
                # catch-all handler that serves Streamlit's own endpoints.
                rules = application.default_router.rules
                if isinstance(previous, tuple):
                    rules.remove(previous[1])
                application.add_handlers(r".*", [(EDITOR_ROUTES, EditorHandler)])
                editor_rule = rules.pop(-2)
                rules.insert(0, editor_rule)
                application.settings[MOUNTED] = (VERSION, editor_rule)
            done.set_result(None)
        except Exception as error:
            done.set_exception(error)

    # In Streamlit 1.53.1 the script runs in a session thread, while Tornado owns
    # the runtime event loop. Add the routes on that loop before the browser reloads.
    runtime._get_async_objs().eventloop.call_soon_threadsafe(mount)
    done.result(timeout=10)
    return True


st.set_page_config(page_title="neuroslopper", layout="wide")
if mount_editor():
    st.markdown("[Открыть редактор](./editor/)")
    st.html(
        "<script>window.location.replace(new URL('./editor/', window.location.href));</script>",
        unsafe_allow_javascript=True,
    )
