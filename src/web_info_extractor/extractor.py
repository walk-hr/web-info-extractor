from typing import TypedDict
from urllib.parse import urljoin, urlsplit

import requests
from bs4 import BeautifulSoup


class WebInfo(TypedDict):
    """网页标题、按出现顺序排列的链接及其数量。"""

    title: str
    links: list[str]
    link_count: int


"""
def _is_http_url(url: str) -> bool:
    if any(char.isspace() or ord(char) < 32 for char in url):
        return False
    try:
        parts = urlsplit(url)
        # 访问 port 时，urllib 会检查端口格式和范围。
        return (
            parts.scheme in {"http", "https"}
            and bool(parts.hostname)
            and "\\" not in parts.netloc
            and parts.port != 0
        )
    except ValueError:
        return False
"""


def _is_http_url(url: str) -> bool:
    if any(char.isspace() or ord(char) < 32 for char in url):
        return False

    try:
        parts = urlsplit(url)
        hostname = parts.hostname

        if not hostname or hostname.startswith(".") or ".." in hostname:
            return False

        return (
            parts.scheme in {"http", "https"}
            and "\\" not in parts.netloc
            and parts.port != 0
        )
    except ValueError:
        return False


def parse_html(html: str | bytes, base_url: str) -> WebInfo:
    """解析 HTML，以网页地址为基准补全相对链接，无需联网。"""
    soup = BeautifulSoup(html, "html.parser")
    title = soup.title.get_text(strip=True) if soup.title else ""
    links: list[str] = []
    seen: set[str] = set()

    for anchor in soup.find_all("a", href=True):
        href = anchor["href"].strip()
        if not href or href.startswith("#"):
            continue
        # 新增
        if any(char.isspace() or ord(char) < 32 for char in href):
            continue
        try:
            # 避免 urljoin 将缺少主机名的绝对地址当作相对路径。
            parts = urlsplit(href)
            if (parts.scheme or href.startswith("//")) and not parts.hostname:
                continue
            absolute = urljoin(base_url, href)
        except ValueError:
            continue
        if _is_http_url(absolute) and absolute not in seen:
            seen.add(absolute)
            links.append(absolute)

    return {"title": title, "links": links, "link_count": len(links)}


class WebInfoExtractor:
    """请求网页并提取标题和链接。"""

    def __init__(self, timeout: float = 10) -> None:
        self.timeout = timeout

    def extract(self, url: str) -> WebInfo:
        """请求失败时抛出 RuntimeError，地址无效时抛出 ValueError。"""
        if not _is_http_url(url):
            raise ValueError("请输入有效的 HTTP 或 HTTPS 网页地址。")
        try:
            response = requests.get(url, timeout=self.timeout)
            response.raise_for_status()
        except requests.RequestException as exc:
            raise RuntimeError(f"网页请求失败：{exc}") from exc

        content_type = response.headers.get("Content-Type", "").lower()
        html = response.text if "charset=" in content_type else response.content
        return parse_html(html, response.url)
