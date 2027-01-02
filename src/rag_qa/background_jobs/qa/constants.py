# 投递问答和资料入库任务使用的队列名。
class QueueConstants:
    NAME: str = "rag_qa:qa"


# QA worker 的 Redis 消费组名。
class ConsumerGroupConstants:
    QA: str = "rag_qa_qa_worker"


# 注册和投递任务时共用的 Taskiq 任务名。
class TaskConstants:
    STREAM_ANSWER: str = "rag_qa.qa.stream_answer"
    INGEST: str = "rag_qa.materials.ingest"
