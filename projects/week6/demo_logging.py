import logging
from pathlib import Path

# 1. 日志目录：日志文件不会自己建文件夹，目录不存在会直接报错
LOG_DIR = Path(__file__).parent / "logs"
LOG_DIR.mkdir(parents=True, exist_ok=True)

# 2. 拿一个 logger，名字就是模块名
logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

# 3. handler 决定写到哪
handler = logging.FileHandler(LOG_DIR / "demo.log", encoding="utf-8")

# 4. formatter 决定一行长什么样
handler.setFormatter(logging.Formatter(
    "%(asctime)s | %(name)s | %(levelname)-7s | %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
))
logger.addHandler(handler)

# 5. 试三条不同级别
logger.debug("代码调试")
logger.info("程序启动，日志文件已建好")
logger.warning("可预期的异常走这里，比如 404")
logger.error("意外情况走这里，比如代码有 bug")
print("跑完了，去 week6/logs/demo.log 看")