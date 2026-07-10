# WorkBuddy 入门手册 · 橙皮书系列

> 非官方开源指南 · 持续更新版
> 编著：武小森

一份系统性的 WorkBuddy（腾讯全场景 AI Agent 桌面工作台）使用指南，参考 Codex 橙皮书的写作风格，覆盖从安装配置到自动化实战的全链路内容。现以「入门手册」形式重新设计并发布。

🌐 **在线阅读（GitHub Pages）**：https://diyiwuyan.github.io/workbuddy-orange-book/

## 内容结构

| 篇章 | 内容 |
|---|---|
| 第一篇 | 先搞懂 WorkBuddy 是什么（产品定位 / 三大模式 / 同类对比） |
| 第二篇 | 安装、配置与界面认识（界面布局 / 权限模式 / 模型选择） |
| 第三篇 | 核心功能详解（Skill / 专家 / 记忆 / 自动化 / 连接器 / 助理） |
| 第四篇 | 标准工作流（7 步链路 + 任务模板库） |
| 第五篇 | 实战案例库（日报自动化 / 数据分析 / 内容创作 / 代码审查 / 竞品监控） |
| 附录 | Skill 开发指南 / MCP 配置参考 / 模型选择对照表 / 指令速查表 / 避坑指南 |

## 文件说明

- `WorkBuddy橙皮书.md` — Markdown 原稿
- `WorkBuddy橙皮书.html` — 精美排版 HTML（可直接浏览器打印为 PDF）
- `WorkBuddy橙皮书.pdf` — PDF 版本
- `md2html.py` — Markdown → HTML 转换脚本
- `generate-pdf.js` — Playwright PDF 生成脚本
- `imgs/` — 文中嵌入的界面截图
- `xhs-images/` — 小红书宣传图（SVG 源文件）

## 阅读路线

| 路线 | 适合人群 | 阅读顺序 |
|---|---|---|
| 快速上手 | 第一次用 WorkBuddy | 0 → 1 → 2 → 4 → 案例 |
| 办公核心 | 运营 / 数据 / 行政 | 1 → 2 → 3 → 4 |
| 开发者路线 | 程序员 / 技术负责人 | 1 → 2 → 3 → 案例4 |
| 自动化专题 | 想搭建自动化的人 | 2 → 3.4 → 案例5 |

## 使用方式

1. 直接阅读 `WorkBuddy橙皮书.pdf`
2. 或在浏览器打开 `WorkBuddy橙皮书.html`，按 ⌘+P 打印为 PDF
3. 或访问在线落地页 https://diyiwuyan.github.io/workbuddy-orange-book/ 一键在线阅读 / 下载
4. 如需自行重新生成：
   ```bash
   python3 md2html.py WorkBuddy橙皮书.md WorkBuddy橙皮书.html
   node generate-pdf.js
   ```

## 联系方式

- 编著：武小森
- GitHub 仓库：https://github.com/diyiwuyan/workbuddy-orange-book
- 知识星球 / 公众号 / 视频号 / 个人微信：见橙皮书第 2 页

## 版本

- v1.0 · 2026.07.10 — 重新定位为《WorkBuddy 入门手册》；重做封面与扉页、联系方式卡片化、目录改为可视化卡片网格；视觉升级为橙系精致风
- v0.2.2 · 2026.07.04 — 前一版橙皮书

## 声明

本橙皮书为非官方指南，不代表 WorkBuddy 官方文档或产品承诺。所有功能以 WorkBuddy 官方文档和实际版本为准。

## License

CC BY-NC-SA 4.0（署名-非商业性使用-相同方式共享）
