import argparse

from .extractor import WebInfoExtractor, parse_html

__all__ = ["WebInfoExtractor", "parse_html", "main"]


def main() -> None:
    """从命令行读取网页地址并输出提取结果。"""
    parser = argparse.ArgumentParser(description="提取网页标题和链接")
    parser.add_argument("url", help="以 http:// 或 https:// 开头的网页地址")
    args = parser.parse_args()
    try:
        result = WebInfoExtractor().extract(args.url)
    except (ValueError, RuntimeError) as exc:
        parser.exit(1, f"{exc}\n")

    print(f"Title: {result['title']}")
    print(f"Links: {result['link_count']}")
    for link in result["links"]:
        print(f"- {link}")
