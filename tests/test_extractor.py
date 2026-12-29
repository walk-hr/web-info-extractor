import sys
from unittest.mock import patch

import pytest
import requests

from web_info_extractor import WebInfoExtractor, main, parse_html

URL = "https://example.test/news/index.html"


@pytest.fixture(autouse=True)
def mock_get():
    """替换整个测试模块的 HTTP 请求，避免访问网络。"""
    with patch("web_info_extractor.extractor.requests.get", autospec=True) as get:
        get.return_value.url = URL
        get.return_value.headers = {}
        yield get


def test_title_and_links_in_first_seen_order():
    html = """
    <title>  新闻 &amp; 公告  </title>
    <a href=" story ">文章</a>
    <a href="../about">关于</a>
    <a href="/news/story">重复</a>
    <a href="//cdn.test/img">图片</a>
    <a href="http://other.test/">外站</a>
    <a href="https://example.test/about">重复</a>
    """
    assert parse_html(html, URL) == {
        "title": "新闻 & 公告",
        "links": [
            "https://example.test/news/story",
            "https://example.test/about",
            "https://cdn.test/img",
            "http://other.test/",
        ],
        "link_count": 4,
    }


def test_missing_title_keeps_links():
    assert parse_html('<a href="/docs">Docs</a>', URL) == {
        "title": "",
        "links": ["https://example.test/docs"],
        "link_count": 1,
    }


def test_no_valid_links():
    html = """
    <title>Home</title><a>empty</a><a href=" "></a><a href="#top"></a>
    <a href="javascript:void(0)"></a><a href="mailto:a@example.test"></a>
    <a href="ftp://files.test/a"></a><a href="https://"></a>
    <a href="a\tb"></a><a href="/a\nb"></a>
    """
    assert parse_html(html, URL) == {"title": "Home", "links": [], "link_count": 0}


@pytest.mark.parametrize(
    "url",
    [
        "https://",
        "https://.example.test/",
        "https://bad..test/",
        "https://example.test/a b",
        "https://example.test:65536/",
        "https://example.test:0/",
        "https://bad\\host.test/",
    ],
)
def test_invalid_address_rejected_before_request(url, mock_get):
    with pytest.raises(ValueError, match="请输入有效的 HTTP 或 HTTPS"):
        WebInfoExtractor().extract(url)
    mock_get.assert_not_called()


def test_malformed_links_do_not_interrupt_extraction():
    html = """
    <a href="https://[broken">broken IPv6</a>
    <a href="https://example.test:bad/">bad port</a>
    <a href="https://bad..test/">bad host</a>
    <a href="/ok">valid</a>
    """
    assert parse_html(html, URL) == {
        "title": "",
        "links": ["https://example.test/ok"],
        "link_count": 1,
    }


def test_request_uses_final_url_and_declared_charset(mock_get):
    response = mock_get.return_value
    response.url = "https://new.test/blog/"
    response.headers = {"Content-Type": "text/html; charset=utf-8"}
    response.text = '<title>文章</title><a href="post">阅读</a>'
    result = WebInfoExtractor(timeout=3).extract(URL)
    mock_get.assert_called_once_with(URL, timeout=3)
    response.raise_for_status.assert_called_once_with()
    assert result == {
        "title": "文章",
        "links": ["https://new.test/blog/post"],
        "link_count": 1,
    }


def test_http_error(mock_get):
    error = requests.HTTPError("404 Not Found")
    mock_get.return_value.raise_for_status.side_effect = error
    with pytest.raises(RuntimeError, match="网页请求失败.*404") as exc:
        WebInfoExtractor().extract(URL)
    assert exc.value.__cause__ is error


def test_timeout(mock_get):
    error = requests.Timeout("read timed out")
    mock_get.side_effect = error
    with pytest.raises(RuntimeError, match="read timed out") as exc:
        WebInfoExtractor().extract(URL)
    mock_get.assert_called_once_with(URL, timeout=10)
    assert exc.value.__cause__ is error


def test_cli_success(monkeypatch, capsys, mock_get):
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", URL])
    mock_get.return_value.content = (
        b'<title>Example Page</title><a href="/docs"></a><a href="/about"></a>'
    )
    main()
    output = capsys.readouterr()
    assert output.err == ""
    assert output.out == (
        "Title: Example Page\nLinks: 2\n"
        "- https://example.test/docs\n- https://example.test/about\n"
    )


def test_cli_missing_argument(monkeypatch, capsys, mock_get):
    monkeypatch.setattr(sys, "argv", ["web-info-extractor"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 2
    assert "url" in capsys.readouterr().err
    mock_get.assert_not_called()


def test_cli_request_failure(monkeypatch, capsys, mock_get):
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", URL])
    mock_get.side_effect = requests.ConnectionError("offline")
    with pytest.raises(SystemExit) as exc:
        main()
    output = capsys.readouterr()
    assert exc.value.code == 1
    assert output.out == ""
    assert "网页请求失败：offline" in output.err


def test_cli_invalid_url(monkeypatch, capsys, mock_get):
    monkeypatch.setattr(sys, "argv", ["web-info-extractor", "ftp://files.test"])
    with pytest.raises(SystemExit) as exc:
        main()
    assert exc.value.code == 1
    assert "请输入有效的 HTTP 或 HTTPS" in capsys.readouterr().err
    mock_get.assert_not_called()
