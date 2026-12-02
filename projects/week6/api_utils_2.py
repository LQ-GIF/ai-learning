import requests
import logging
from pathlib import Path
import time

LOG_API = Path(__file__).parent / "logs"
LOG_API.mkdir(parents=True, exist_ok=True)

logger = logging.getLogger(__name__)
logger.setLevel(logging.INFO)

def logs_handler():
    handler = logging.FileHandler(LOG_API / "api_test.log", encoding="utf-8")
    handler.setFormatter(logging.Formatter(
        "%(asctime)s | %(name)s | %(levelname)-7s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    ))
    logger.addHandler(handler)

def fetch_json(url, timeout=10):
    start = time.perf_counter()
    try:
        response = requests.get(url, timeout=timeout)
        response.raise_for_status()
        elapsed = time.perf_counter() - start
        logger.info("%s 请求成功 | 状态码 %s | 耗时 %.0fms", url, response.status_code, elapsed * 1000)
        return response.json()
    except requests.exceptions.HTTPError:
        print(f"{url} 异常, 状态码为: {response.status_code}")
        elapsed = time.perf_counter() - start
        logger.warning("%s 请求失败 | 状态码 %s | 耗时 %.0fms", url, response.status_code, elapsed * 1000)
        return None
    except requests.exceptions.Timeout:
        print(f"{url} 连接超时, 请检查网络")
        elapsed = time.perf_counter() - start
        logger.warning("%s 连接超时 | 耗时 %.0fms", url, elapsed * 1000)
        return None
    except requests.exceptions.ConnectionError:
        print(f"{url} 连接失败, 请检查网络")
        elapsed = time.perf_counter() - start
        logger.warning("%s 连接失败 | 耗时 %.0fms", url, elapsed * 1000)
        return None
    except requests.exceptions.JSONDecodeError:
        print(f"{url} 返回的内容不是 JSON(状态码 {response.status_code})，请核对该地址是否返回 JSON")
        elapsed = time.perf_counter() - start
        logger.warning("%s 返回内容格式错误 | 状态码 %s | 耗时 %.0fms", url, response.status_code, elapsed * 1000)
        return None
    except Exception as e:
        print(f"{url} 出现未知错误, 错误信息: {e}")
        elapsed = time.perf_counter() - start
        logger.error("%s 出现未知错误 | 耗时 %.0fms", url, elapsed * 1000)
        return None

'''
if __name__ == "__main__":
    url = "https://httpbin.org/get"
    logs_handler()
    a = fetch_json(url)
    print(a)
    '''

def main():
    URL1 = "https://httpbin.org/get"
    URL2 = "https://httpbin.org/status/404"
    URL3 = "https://httpbin.org/status/500"
    URL4 = "https://httpbin.org/status/300"
    URL5 = "https://nonexistent-abcxyz.com"
    URL6 = "https://github.com/LQ-GIF"
    URL7 = "httpbin.org/get"
    URL_list = [URL1, URL2, URL3, URL4, URL5, URL6, URL7]
    logs_handler()
    for u in URL_list:
        data = fetch_json(u)
        if data is None:
            continue
if __name__ == "__main__":
    main()