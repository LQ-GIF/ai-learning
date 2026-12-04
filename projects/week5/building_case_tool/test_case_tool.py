import pytest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent))
import models 
from data_loader import load_case, export_result
import csv

FAKE_CASES = [
    {"案例名": "甲馆",   "城市": "杭州",     "类型": "文化", "面积": 800},
    {"案例名": "乙楼",   "城市": "杭州",     "类型": "教育", "面积": 600},
    {"案例名": "丙院",   "城市": "上海",     "类型": "文化", "面积": 1200},
    {"案例名": "丁厦",   "城市": "杭州湾新区", "类型": "办公", "面积": 400},
]


# Arrange 准备
TOOL_DIR = Path(__file__).parent

@pytest.fixture(autouse=True)
def run_in_tool_dir(monkeypatch):
    monkeypatch.chdir(TOOL_DIR)

def test_single_condition_filter(monkeypatch):
    monkeypatch.setattr(models, "load_case", lambda: FAKE_CASES)
    # Act 执行
    hz_data = models.search_cases(city="杭州")

    # Assert 1  结果非空
    assert len(hz_data) > 0
    # Assert 2  每一条的城市都是 "杭州"
    for hz_line in hz_data:
        assert hz_line["城市"] == "杭州"
    # Assert 3  数量等于 CSV 里杭州的真实条数
    assert len(hz_data) == 2
    # Assert 4  案例名及其位置是否正确
    assert hz_data[0]["案例名"] == "甲馆"
    assert hz_data[1]["案例名"] == "乙楼"

def test_multi_criteria_filter(monkeypatch):
    monkeypatch.setattr(models, "load_case", lambda: FAKE_CASES)
    # Act 执行
    filter_data = models.search_cases(city="杭州", case_type="教育")
    # Assert 1  每一条同时满足城市=="杭州"和类型=="教育"
    for filter_line in filter_data:
        assert filter_line["城市"] == "杭州" and filter_line["类型"] == "教育"
    # Assert 2  数量等于 CSV 里符合条件的真实条数
    assert len(filter_data) == 1
    # Assert 3  案例名及其位置是否正确
    assert filter_data[0]["案例名"] == "乙楼"

def test_condition_not_exist():
    # Act 执行
    data = models.search_cases(city="火星")
    # Assert   返回 []
    assert data == []

def test_file(tmp_path):
    # Act 执行
    data = models.search_cases(city="杭州")
    output_path = tmp_path / "out.csv"
    export_result(data, str(output_path))
    # Assert 1  文件存在
    assert output_path.is_file()
    # Assert 2  表头是 5 列（序号/案例名/城市/类型/面积(㎡)）
    with open(output_path, "r", encoding="utf-8-sig", newline="") as f:
        rows = list(csv.reader(f))
    assert len(rows[0]) == 5 and rows[0] == ['序号', '案例名', '城市', '类型', '面积(㎡)']
    # Assert 3  行数 = 结果条数 + 1
    assert len(rows) == len(data) + 1

def test_real_csv_can_load():
    # Act 执行
    cases = load_case()
    # Assert 1  文件是否读取
    assert len(cases) > 0
    # Assert 2  内容是否正确
    assert "案例名" in cases[0]
    # Assert 3  '面积'的数据类型是否为 int
    assert isinstance(cases[0]['面积'], int)