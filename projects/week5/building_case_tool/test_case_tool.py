import pytest
from pathlib import Path
import sys
sys.path.insert(0, str(Path(__file__).parent))
from models import search_cases
from data_loader import load_case, export_result
import csv

# Arrange 准备
TOOL_DIR = Path(__file__).parent

@pytest.fixture(autouse=True)
def run_in_tool_dir(monkeypatch):
    monkeypatch.chdir(TOOL_DIR)

def test_single_condition_filter():
    # Act 执行
    hz_data = search_cases(city="杭州")

    # Assert 1  结果非空
    assert hz_data is not None
    # Assert 2  每一条的城市都是 "杭州"
    for hz_line in hz_data:
        assert hz_line["城市"] == "杭州"
    # Assert 3  数量等于 CSV 里杭州的真实条数
    data = load_case()
    result = [c for c in data if c['城市'] == "杭州"]
    assert len(hz_data) == len(result)

def test_multi_criteria_filter():
    # Act 执行
    filter_data = search_cases(city="杭州", case_type="教育")
    # Assert 1  每一条同时满足城市=="杭州"和类型=="教育"
    for filter_line in filter_data:
        assert filter_line["城市"] == "杭州" and filter_line["类型"] == "教育"
    # Assert 2  数量等于 CSV 里符合条件的真实条数
    data = load_case()
    result = [c for c in data if c['城市'] == "杭州" and c['类型'] == "教育"]
    assert len(filter_data) == len(result)

def test_condition_not_exist():
    # Act 执行
    data = search_cases(city="火星")
    # Assert   返回 []
    assert data == []

def test_file(tmp_path):
    # Act 执行
    data = search_cases(city="杭州")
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