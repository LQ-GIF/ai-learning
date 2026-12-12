# W7 Day5 学习笔记：案例查询命令行工具重构为API（CSV数据源+四条件筛选+测试）
日期：2026/12/11

## 今日学习内容
- 跨文件夹调用目标文件：从 pathlib 模块中调用 Path 这个类，`__file__` 是当前文件的绝对路径，`Path(__file__)`的作用是把绝对路径转换为 Path 对象，将绝对路径转换为 Path 对象后，用 `resolve()` 对该路径做清洗，由该路径再往上 `parent` 两次到 `projects/` 文件夹（注：第一次 `parent` 是由该文件退到该文件所在的文件夹位置），再从 `projects/` 文件夹开始往下走 `week5/building_case_tool/` 不管从哪个目录启动，都能找到。
- 将 W5 写的建筑案例命令行工具改造为 API 工具，数据源为 W5 的 `cases.csv` 文件
- 调用 TestClient 为这个建筑案例 API 工具写测试，确保工具中的功能正常运行

## 知识点对比表（命令行 vs API）

| 对比项 | 命令行版（W5） | API 版（今天） |
|---|---|---|
| 接收参数 | argparse 的 --city | FastAPI 的 ?city= |
| 数据从哪来 | load_case() 读 CSV | 同样读 CSV |
| 结果长什么样 | print 到终端 | JSON 响应 |
| 字段名 | 中文（案例名 / 城市…） | 英文（name/location…） |
| 谁来校验 | 没有（type=int 只转不拦） | Pydantic + 422 |
| 出错怎么办 | 打印提示 | 500 / 404 / 422 |

## 今天写的代码
- `projects/week7/response_model.py`：在昨天 `response_model.py` 文件的基础上，参照 W5 的建筑案例命令行工具进行改造，加 `load_rows` 读 CSV、加 `to_out` 翻译字段、查询参数从 3 个变 4 个。
- `projects/week7/test_api_query.py`：为改造后的 `response_model.py` 文件写 pytest 测试，用来测试工具中的功能能否正常运行

## 遇到的问题
- 详情：用 load_rows 函数将解析出的 CSV 表格中的数据直接放到 FastAPI 的 GET 窗口中使用，结果浏览器返回 500 状态码和 `Internal Server Error`，并且终端出现详细报错信息
- 原因：用 load_rows 函数解析出的 CSV 表格数据的键是 "案例名"，"城市"这类的中文键名，且没有 id，而 GET 窗口中 CaseOut 检查清单中要求的键为 "location", "area" 这类的英文键名，同时还要有对应的 id，两边数据的类型和格式对不上，故系统出现以下报错
```
fastapi.exceptions.ResponseValidationError: 32 validation errors:
  {'type': 'missing', 'loc': ('response', 0, 'id'), 'msg': 'Field required',
   'input': {'案例名': '西湖边现代咖啡馆', '城市': '杭州', '类型': '商业', '面积': '150'}}
```
- 解决方法：写一个转换函数 to_out，将解析出的 CSV 表格数据的中文键名转换为 CaseOut 检查清单要求的英文键名，并给每条数据打上 id，转换完成后再放到 FastAPI 的 GET 窗口中使用

## 没搞懂的地方
- 为什么 `keyword` 用 `in` 而 `city` 用 `==`？换成 `in` 会怎样？
- 今天的 `id` 是行号，如果 CSV 中间插一条，会发生什么？

### 结论
- 如果 `city` 换成 `in`，那么凡是带杭州的地名都会被筛选，比如 "杭州湾新区"，名字带 "杭州" 实际地址却在浙江宁波
- 在中间插一条后，它后面所有数据的 id 集体 +1 错位。不会重复，但以前发出去的 `/cases/8` 会突然指向另一条案例。

## 今天的收获
- 将 W5 的建筑案例命令行工具改造为 API 版，使该程序再客户端也能实现和命令行一样的功能和操作，已经接触到了工程项目的雏形了
- 意识到了读懂报错信息的重要性，今天遇到的问题中，浏览器浏览器里只有一句 `Internal Server Error`，什么细节都没有。真正的报错在终端 ——`ResponseValidationError: 32 validation errors`，第一条就写着 `loc: ('response', 0, 'id')`、`input` 是中文键 `案例名`。
    教训：**500 永远先去终端看 traceback，别在浏览器上找线索。**