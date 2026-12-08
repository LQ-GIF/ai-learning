import requests
from pydantic import ValidationError
from case_model import CaseCreate

URL = "http://127.0.0.1:8000"

def try_post(payload: dict) -> None:
    response = requests.post(f"{URL}/cases", json=payload)
    print(response.status_code, response.text)

def check_model() -> None:
    try:
        CaseCreate(name="楼")
    except ValidationError as e:
        print(f"{e.error_count()} 个错误")
        for err in e.errors():
            print(err["loc"], err["msg"])

if __name__ == "__main__":
    try_post({"name": "未来科技城研发楼", "location": "杭州", "case_type": "办公"})
    try_post({"name": "未来科技城研发楼", "case_type": "办公"})
    try_post({"name": "楼", "location": "杭州", "case_type": "办公"})
    try_post({"name": "未来科技城研发楼", "location": "杭州", "case_type": "办公", "area": 5400})
    print("=== 模型层（不需要启动服务）===")
    check_model()