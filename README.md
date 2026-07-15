# 个人学习笔记助手

基于 AI 智能体的个人学习笔记管理与检索工具。智能体可以接收用户目标，自动规划并执行笔记搜索、总结等任务。

## 项目目标

帮助用户高效管理和检索个人学习笔记，通过智能体自动完成笔记搜索、内容总结等操作，提升学习效率。

## 目标用户

需要管理和检索大量学习笔记的学生和个人学习者。

## 功能列表

- **智能体对话**: 输入目标，智能体自动规划并执行搜索、总结等任务
- **快捷搜索**: 直接搜索本地笔记内容
- **模型连通检测**: 验证大模型 API 配置是否正确
- **安全护栏**: 自动拦截敏感词输入，限制文件访问路径

## 项目仓库地址

[请在此填写你的 GitHub 仓库地址]

## 目录结构

```
note-agent/
├── README.md              # 项目说明
├── .env.example           # 环境变量示例
├── requirements.txt       # Python 依赖
├── Dockerfile             # Docker 构建文件
├── web_app.py             # Web UI 入口 (Gradio)
├── check_model.py         # 模型连通性检测脚本 (CLI)
├── src/
│   ├── agent.py           # 智能体核心逻辑
│   ├── model_client.py    # 大模型 API 客户端
│   ├── tools.py           # 工具函数 (搜索、总结)
│   └── guardrails.py      # 安全护栏
├── tests/
│   └── test_agent.py      # 自动化测试
├── data/
│   └── sample_notes.txt   # 示例笔记数据
├── logs/
│   └── agent.log           # 执行日志
└── prompts/                # 提示词目录
```

## 环境准备

### conda 环境

```bash
conda create -n note-agent python=3.11 -y
conda activate note-agent
pip install -r requirements.txt
```

### 环境变量配置

复制 `.env.example` 为 `.env` 并填入真实配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件：

```
API_BASE_URL="你的API地址"
API_KEY="你的API密钥"
MODEL_NAME="模型名称"
```

## 运行命令

### Web UI 启动（推荐）

```bash
python web_app.py
```

启动后访问 http://127.0.0.1:7860

可选参数：

```bash
python web_app.py --host 127.0.0.1 --port 7860
python web_app.py --share  # 创建公开分享链接
```

### CLI 模式

```bash
python src/agent.py
```

### 模型连通性检测

```bash
python check_model.py
```

### 自动化测试

```bash
python -m pytest tests/ -v
```

## Docker 构建与运行

```bash
docker build -t note-agent .
docker run --rm --env-file .env -p 7860:7860 note-agent
```

## 大模型配置

项目使用 OpenAI 兼容接口，通过 `.env` 配置：

- `API_BASE_URL`: API 基础地址
- `API_KEY`: API 密钥
- `MODEL_NAME`: 模型名称

## MCP 风格工具契约

### search_notes

- **用途**: 在指定的本地笔记目录中搜索与查询匹配的笔记片段
- **输入**: `{"query": "字符串", "top_k": "整数(1-5)", "data_dir": "字符串"}`
- **输出**: `{"items": [{"content": "匹配文本", "source": "文件名"}]}`
- **失败**: query 为空返回 `validation_error`，目录不存在返回 `knowledge_base_missing`
- **安全边界**: 只读取项目 data 目录下的 .txt 文件

### summarize_notes

- **用途**: 调用大模型对笔记内容进行总结
- **输入**: `{"note_content": "字符串"}`
- **输出**: `{"summary": "总结文本"}`
- **失败**: 内容太短返回 `input_too_short`，调用失败返回 `summarization_failed`
- **安全边界**: 输入截断为前 1000 字符，输出限制 200 词元

## 已知限制

- 笔记搜索基于简单的字符串匹配，不支持语义搜索
- 智能体规划逻辑基于关键词匹配，复杂目标可能规划不准确
- 模型总结质量取决于所接入大模型的能力
