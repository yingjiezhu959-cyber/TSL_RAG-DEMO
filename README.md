# TSL RAG 问答助手

这是一个面向量化投资课程和 TinySoft / 天软 TSL 编程的本地 RAG 项目。项目包含知识库问答、知识库批量入库和 TSL Agent Benchmark 消融实验。

## 功能

- `app_qa.py`：Streamlit 问答应用，支持课程概念解释、TSL 代码生成和代码检查。
- `app_file_uploader.py`：知识库上传工具，支持批量上传 TXT 文件并写入本地 Chroma 向量库。
- `run_all_experiments.py`：Benchmark 与消融实验脚本，对比无 RAG、完整 RAG、概念库、代码库和不同 Prompt 的效果。
- `kb_sources/`：知识库源文件，分为 `concept_only`、`code_only` 和 `full`。
- `benchmark_tsl_agent.jsonl`：评测题集。

## 项目结构

```text
.
├── app_qa.py                 # 知识库问答前端
├── app_file_uploader.py      # 知识库上传/入库前端
├── rag.py                    # RAG 链路与提示词编排
├── knowledge_base.py         # 文本切分、去重和向量入库
├── vector_stores.py          # Chroma 检索封装
├── config_data.py            # 模型、向量库和切分参数
├── prompts.py                # Benchmark Prompt
├── run_all_experiments.py    # Benchmark / 消融实验
├── kb_sources/               # 可提交的知识库源文本
├── benchmark_tsl_agent.jsonl # Benchmark 数据
└── requirements.txt
```

以下目录是运行产物，默认不会提交到 GitHub：

- `chroma_db/`
- `experiment_dbs/`
- `chat_history/`
- `benchmark_results/`
- `__pycache__/`

## 安装

建议使用 Python 3.12。

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

配置 DashScope API Key：

```powershell
$env:DASHSCOPE_API_KEY="your_api_key_here"
```

也可以参考 `.env.example` 保存本地环境变量，但不要提交真实密钥。

## 运行

启动问答应用：

```powershell
python -m streamlit run app_qa.py --server.port 8501
```

启动知识库上传工具：

```powershell
python -m streamlit run app_file_uploader.py --server.port 8502
```

运行 Benchmark：

```powershell
python run_all_experiments.py
```

Windows 下也可以双击：

- `run_qa.bat`
- `run_uploader.bat`
- `run_benchmark.bat`

## 知识库说明

`kb_sources/` 中的 TXT 文件是知识库源资料。上传页会将文本切分、向量化并写入本地 `chroma_db/`。如果内容重复，系统会根据 MD5 记录跳过。

如果要重新生成向量库，可以保留 `kb_sources/`，删除本地 `chroma_db/` 后重新通过上传页入库。

## 模型配置

模型配置位于 `config_data.py`：

- Embedding：`text-embedding-v4`
- Chat：`qwen3-max`
- 向量库：Chroma

具体模型名称可以按 DashScope 当前可用模型调整。

