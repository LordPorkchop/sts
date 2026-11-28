from pathlib import Path

CONFIG_PATH = Path(__file__).parent.parent / "config.json"


class ReadOnlyConfig:
    def __init__(self):
        pass


class ReadWriteConfig:
    def __init__(self):
        pass
