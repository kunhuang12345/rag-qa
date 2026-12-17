from rag_qa.core.config import settings  # noqa: F401  启动时加载并校验配置


def main() -> None:
    print(settings.db.model_dump)


if __name__ == "__main__":
    main()
