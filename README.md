# 小航 · 郑州航院校园信息助手

郑州航空工业管理学院校园信息查询 AI 助手。

## 功能特性

- 🤖 AI 智能问答，支持三类用户身份（新生/在校生/教师）
- 📋 身份分流 Prompt，不同身份不同回答风格
- 📞 电话黄页静态兜底，API 挂了也能查
- 🔀 推荐问题按钮，快速查询常见问题
- ⚠️ 完善的异常处理（超时、网络错误、Key 失效等）

## 技术栈

- Streamlit - Web 界面框架
- 硅基流动（SiliconFlow）API - AI 模型调用
- Python requests - HTTP 请求

## 快速开始

### 安装依赖

```bash
pip install -r requirements.txt
```

### 配置 API Key

创建 `.streamlit/secrets.toml` 文件：

```toml
API_KEY = "your_siliconflow_api_key"
```

或者设置环境变量：

```bash
export API_KEY=your_siliconflow_api_key
```

### 运行项目

```bash
cd src
streamlit run app.py
```

## 项目结构

```
xiaohang_helper/
├── src/                    # 源代码目录
│   ├── app.py              # Streamlit 主程序
│   ├── prompts.py          # Prompt 工程模块
│   ├── config/             # 配置文件
│   ├── utils/              # 工具函数
│   ├── api/                # API 调用层
│   └── services/           # 业务逻辑层
├── data/                   # 数据文件
│   ├── raw/                # 原始数据（Markdown 文件）
│   └── processed/          # 处理后的数据
├── tests/                  # 测试用例
├── requirements.txt        # 生产依赖
└── README.md
```

## API 规范

- URL: `https://api.siliconflow.cn/v1/chat/completions`
- Model: `Qwen/Qwen2.5-7B-Instruct`
- 解析: `choices[0].message.content`

## 核心认知

> AI 应用 = 一段精心写的 Prompt + 一次 API 调用

## 许可证

MIT License