# AGENTS.md

## 1. 项目目标

本项目是一个基于 Python 的网页信息提取工具。

主要功能：

- 接收用户输入的网页 URL。
- 使用 requests 获取网页 HTML。
- 使用 BeautifulSoup 解析网页标题和超链接。
- 将相对链接转换为绝对链接。
- 仅保留有效的 HTTP 和 HTTPS 链接。
- 按首次出现顺序去重。
- 输出网页标题、链接列表及链接数量。
- 合理处理 HTTP 请求异常。

## 2. 开发工具

- Python 3.12
- uv：管理 Python 环境及依赖。
- requests：发送 HTTP 请求。
- beautifulsoup4：解析 HTML。
- pytest：自动化测试。
- pytest-cov：覆盖率分析。
- Ruff：代码质量检查及格式化。
- pre-commit：Git 提交前检查。
- Git：版本控制。

## 3. 项目结构

- src/web_info_extractor/：存放项目源代码。
- tests/：后续存放自动化测试。
- pyproject.toml：项目及依赖配置。
- uv.lock：依赖锁定文件。
- README.md：项目说明。

## 4. 编码规范

- 遵循 PEP 8 编码规范。
- 使用具有明确含义的变量名和函数名。
- 为主要函数和类编写必要的文档字符串。
- 尽量使用类型注解。
- 将 HTML 解析与 HTTP 请求逻辑分离。
- 避免不必要的复杂设计。
- 核心业务代码原则上不超过150行。

## 5. Coding Agent 行为要求

- 修改代码前先阅读本文件。
- 仅完成当前开发阶段指定的任务。
- 使用 uv 管理依赖，不直接使用 pip 安装项目依赖。
- HTTP 请求必须设置超时。
- 自动化测试不得依赖真实网站。
- 不得通过覆盖率排除规则人为提高覆盖率。
- 不得擅自修改 Git 提交历史。
- 未经用户允许不得执行 Git commit 或 Git push。
- 完成任务后说明修改的文件、实现内容及验证结果。