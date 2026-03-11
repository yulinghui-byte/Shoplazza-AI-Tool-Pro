# 🚀 店匠 AI 增长大脑 Pro (Shoplazza AI Expert Pro)

## 📖 项目简介
本项目是一个基于大模型 (Claude 3.7) 和 Python 爬虫技术的电商独立站智能诊断系统。它能够深度抓取目标网站的 DOM 结构与真实文本内容，从 SEO、性能、用户体验、安全保障、内容丰满度和转化率 **六大维度** 对站点进行全视角健康度评估，并生成专业的可视化雷达图报告。

## ✨ 核心功能
* **🕵️‍♂️ 智能指纹识别**：自动检测目标站点是否基于店匠 (Shoplazza) 架构。
  * **非店匠站点**：动态测算由于系统瓶颈流失的 GMV，并提供“一键迁移”至店匠的引导。
  * **店匠站点**：结合真实诊断数据，基于店匠全量官方插件库，由 AI 智能匹配并推荐最适合的增长与转化插件。
* **📊 深度页面体检**：自动计算 LCP 预估指标，验证 ALT 属性、Schema 完整度及 H1/H2 语义层级。
* **🤖 AI 靶向建议**：对接 LiteLLM 接口，利用 Claude 模型分析真实网页文本，给出具体的转化漏斗阻碍点及解决方案。
* **📈 动态可视化报告**：内置 Chart.js 雷达图与进度条，直观展示各项评分。

## 🛠️ 技术栈
* **后端**：Python 3, Flask, BeautifulSoup4, Requests
* **前端**：HTML5, CSS3, 原生 JavaScript, Chart.js, FontAwesome
* **AI 引擎**：LiteLLM (Bedrock-Claude-3-7-Sonnet)
* **部署环境**：Linux (CentOS/Ubuntu), Gunicorn, Nginx (可选)

## ⚙️ 环境变量配置
在项目根目录创建 `.env` 文件，并填入以下参数：
```ini
CLAUDE_API_KEY=your_api_key_here
PORT=5000
