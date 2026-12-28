#### RAG 知识问答系统（2-3周）

**项目描述：**
基于企业文档构建一个智能知识问答系统，支持多格式文档解析、混合检索、多轮对话。

**技术栈：**
- 框架：LangChain + LangGraph
- 向量数据库：Milvus（体现生产级考量）
- Embedding：BGE-M3 或 GTE
- Re-ranker：BGE-Reranker-v2
- LLM：Qwen2.5-72B（API）或 DeepSeek-V3
- 前端：Streamlit / Gradio
- 后端：FastAPI

**核心架构：**
```
用户查询 → 查询理解（改写/分类）
         → 混合检索（稠密和 BM25 各取 30 个子块，RRF 取前 20 个）
         → Re-ranking（重排后取前 5 个子块）
         → 上下文组装（压缩+排序）
         → LLM 生成（带引用标注）
         → 后处理（幻觉检测+格式化）
```

**实现步骤：**

1. **文档处理流水线**
   - 支持 PDF、Word、Markdown、HTML 格式
   - 智能分割：先按结构分割（标题/段落），再按语义分割
   - 元数据提取：标题、来源、时间等
   - 构建索引：向量索引 + BM25 倒排索引

2. **检索系统**
   - 稠密检索用 Embedding 和 Milvus 取前 30 个子块
   - BM25 检索取前 30 个子块
   - Milvus RRF 融合后取前 20 个子块
   - BGE-Reranker 重排后取前 5 个子块
   - 查询改写：Multi-Query + HyDE

3. **生成系统**
   - System Prompt 设计：角色、规则、格式
   - 上下文管理：Lost-in-the-Middle 优化
   - 引用溯源：标注信息来源
   - 幻觉检测：NLI 模型验证

4. **多轮对话**
   - 对话历史管理
   - 指代消解（"这个"指代什么）
   - 查询带上上下文

5. **评估和优化**
   - RAGAs 自动评估
   - 构建测试集（至少 100 个 Q&A pair）
   - 各模块 A/B 测试

**项目亮点（面试时重点讲）：**
- 混合检索 + Re-ranking 使检索 Recall@5 提升 15%
- 使用 semantic chunking 替代固定分割，答案准确率提升 10%
- 幻觉检测模块将无据回答率从 12% 降到 3%
- 支持增量更新，新文档 5 分钟内可检索