# AGENTS.md

## 1. 项目目标

- 用 requests 获取网页，默认超时 10 秒。用 BeautifulSoup 解析 HTML，不执行 JavaScript 或访问提取出的链接。
- 以重定向后的最终 URL 补全相对链接，仅保留有效的 HTTP/HTTPS 地址，按首次出现顺序去重。
- 返回 `title`、`links` 和 `link_count`。缺少标题时返回空字符串，无有效链接时返回空列表和 0。
- 地址无效时抛出 `ValueError`，请求失败时抛出 `RuntimeError` 并保留原始异常。

## 2. 开发工具

使用 Python 3.12 和 uv 管理环境与依赖。用 pytest 和 pytest-cov 测试，Ruff 和 pre-commit 检查代码质量。

## 3. 项目结构

```text
web-info-extractor/
├── src/web_info_extractor/
│   ├── __init__.py          # 公共接口与命令行入口 main()
│   └── extractor.py         # URL 校验、网页请求与 HTML 解析
├── tests/test_extractor.py  # 解析、请求、异常与命令行测试
├── .gitignore               # Git 忽略规则
├── .pre-commit-config.yaml  # Ruff 提交前检查
├── .python-version          # 本地 Python 版本
├── AGENTS.md                # Agent 开发规范
├── pyproject.toml           # 依赖、构建、命令行入口与 Ruff 配置
├── README.md                # 使用说明
└── uv.lock                  # 依赖锁文件
```

## 4. 编码规范

- 遵循 PEP 8，命名清晰，为主要函数和类添加类型注解及文档字符串。
- `parse_html()` 只解析 HTML，`WebInfoExtractor.extract()` 负责请求并调用解析函数。
- 核心业务代码约 100 行，原则上不超过 150 行，不计测试、配置、注释和空行。

## 5. Coding Agent 行为要求

- 修改前阅读本文件并检查工作区。只改任务涉及的文件，保留用户已有改动。
- 使用 uv 管理依赖，不直接使用 pip。新增开发依赖用 `uv add --dev <包名>`。
- 未经用户授权，不得提交、推送或改写 Git 历史。

## 6. 环境恢复

以下命令均在项目根目录执行。

```bash
uv sync --locked
```

## 7. 功能运行

```bash
uv run web-info-extractor "https://example.com/"
```

## 8. 自动化测试

```bash
uv run pytest -v
uv run pytest --cov=web_info_extractor --cov-branch --cov-report=term-missing
```

- 用 `mock_get` 模拟 HTTP 请求，禁止访问真实网站。断言应核对实际结果或预期异常。
- 业务代码语句覆盖率须达 100%，分支覆盖率至少 50%。禁止通过排除代码提高覆盖率。
- 分项统计时追加 `--cov-report=json:coverage.json`，从 `totals` 分别计算两项覆盖率，并说明 `missing_branches` 中各分支的位置及未覆盖原因。

## 9. 代码质量检查

Ruff 行宽为 88，启用 `E4`、`E7`、`E9` 和 `F` 规则组。

```bash
uv run ruff check .
uv run ruff format --check .
```

## 10. Git Hook

首次安装钩子后，提交时自动检查暂存的 Python 文件，不自动改写代码。

```bash
uv run pre-commit install
uv run pre-commit run --all-files
```

## 11. 开发完成标准

修改业务代码后，运行测试、覆盖率、Ruff 和 pre-commit 检查，按需更新文档。说明改动及实际验证结果，注明未执行或未通过的检查及原因。
