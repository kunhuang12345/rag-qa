# 投递资料入库任务使用的队列名。
class QueueConstants:
    NAME: str = "rag_qa:ingest"


# 消费资料入库任务的 Redis 消费组名。
class ConsumerGroupConstants:
    INGEST: str = "rag_qa_ingest_worker"


# 注册和投递资料入库任务时共用的 Taskiq 任务名。
class TaskConstants:
    INGEST: str = "rag_qa.materials.ingest"
