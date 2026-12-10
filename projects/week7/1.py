import requests

URL = "http://127.0.0.1:8000/cases"

cases = [
    {"name": "未来科技城研发楼", "location": "杭州", "case_type": "办公", "area": 540},
    {"name": "东部新城住宅", "location": "宁波", "case_type": "住宅", "area": 800},
    {"name": "钱江新城实验小学", "location": "杭州", "case_type": "教育", "area": 1200},
]

for item in cases:
    response = requests.post(URL, json=item)
    print(response.status_code, response.json())
