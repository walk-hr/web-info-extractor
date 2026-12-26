# 网页信息提取工具

输入一个 HTTP 或 HTTPS 网页地址，工具会输出网页标题、去重后的链接数量和链接列表。
它只解析服务器返回的 HTML，不执行 JavaScript，也不会逐个访问提取出的链接。

## 运行

安装 Python 3.12 和 uv 后，在项目根目录运行以下命令。首次运行时，uv 会同步项目依赖。

```powershell
uv run web-info-extractor "https://example.com/"
```

把引号中的网址替换为目标网页地址。使用 `uv run web-info-extractor --help` 查看参数说明。
默认连接和读取超时均为 10 秒。地址无效、请求超时或服务器返回 HTTP 错误时，
命令会输出错误信息并以状态码 1 退出。

## 提取规则

- 读取 `<title>` 文本并去除首尾空白。缺少标题时返回空字符串。
- 从 `<a href="...">` 提取链接，以重定向后的最终网页地址为基准补全相对路径。
- 只保留带主机名的 HTTP 和 HTTPS 地址，跳过空值、纯锚点（如 `#top`）、无效端口和其他协议。
- 按补全后的 URL 字符串去重，保留首次出现的顺序。

## 在 Python 中使用

`WebInfoExtractor().extract(url)` 负责请求并解析网页。已有 HTML 时可以直接调用
`parse_html(html, base_url)`，两个接口返回相同结构的字典。

```python
from web_info_extractor import parse_html

html = '<title>示例</title><a href="/docs">文档</a><a href="/docs">重复链接</a>'
print(parse_html(html, "https://example.com/"))
# {'title': '示例', 'links': ['https://example.com/docs'], 'link_count': 1}
```
