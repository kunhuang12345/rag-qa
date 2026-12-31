# 投递流式问答任务使用的队列名。
class QueueConstants:
    NAME: str = "rag_qa:qa"


# 消费流式问答任务的 Redis 消费组名。
class ConsumerGroupConstants:
    QA: str = "rag_qa_qa_worker"


# 注册和投递流式问答任务时共用的 Taskiq 任务名。
class TaskConstants:
    STREAM_ANSWER: str = "rag_qa.qa.stream_answer"
