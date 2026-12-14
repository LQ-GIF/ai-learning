# W7 周复盘笔记：FastAPI 与 Pydantic
日期：2026/12/14

## 本周学习内容
| 天 | 主题 | 关键收获 |
|---|---|---|
| Day1 | FastAPI | 创建一个 FastAPI 实例，并在该实例的基础上搭建接口，了解脚本与服务的区别 |
| Day2 | Pydantic | 在 Day1 创建的 FastAPI 上搭建一个 POST 接口，并用 BaseModel 检查清单来拦截不合格的数据 |
| Day3 | 路径参数与查询参数 | 了解了路径参数与查询参数的各项区别 |
| Day4 | 响应模型 + 状态码 + HTTPException | 写了第二个 BaseModel 检查清单用来过滤输出的结果，了解了 API 服务处理程序异常的方式 |
| Day5 | 案例查询命令行工具重构为API | 将 W5 的建筑案例命令行工具重构为 API 服务，并写了对应的 pytest 测试程序 |
| Day6 | 更新建筑案例 API 工具 | 对 API 工具的数据源进行了合并优化，使得 POST 接口与 GET 接口实现功能联动 |

## 本周最有价值的收获
上传数据的 id 必须在全量里是唯一且稳定的，每条数据都有且只有一个不同于其他数据的 id，无论数据库内的数据如何变动，id 都必须指向在上传数据时赋予他的数据信息

## 本周印象最深刻的错误
`CASES.append(record)`：
- 详情：一个 dict 塞进 `list[CaseOut]`，`GET /cases` 无参照样 200（被 `response_model` 悄悄转好了），但**任何带筛选的查询、任何查单条，直接 500**。最坑的是浏览器只显示 `Internal Server Error`，真因 `AttributeError: 'dict' object has no attribute 'location'` 只在终端里
- 原因：不是缺字段，是类型不对。 `case.model_dump()` 生成的是 dict，内容其实齐全，但它只认 `c["name"]` 这种方括号取法；而筛选和查找代码写的是 `c.name`、`c.id`，这是 “属性访问”，只有 `CaseOut` 这种对象才有。dict 上没有这个属性，所以进了循环就会报错。无参时四个筛选条件全不进，`GET /cases` 只是把 dict 原样交出去，`response_model` 在出口把 “长得像 CaseOut 的 dict” 翻译成 CaseOut，于是 200——这个 200 是假象，不代表数据合格。
- 解决方法：在写进内存之前就把 dict 变成 CaseOut 对象：`new_case = CaseOut(id=next_id(), **case.model_dump())`，`CASES` 里从此只有 CaseOut。id 原来就配了，真正改的是**类型**；顺带 `internal_note` 也自然没了，因为它本来就不在 CaseOut 的字段表里。
- 补充：同一个 `response_model`，既帮我藏住了 `internal_note`（出口删字段），又骗了我一次（把不合格的 dict 悄悄转成 200）。它负责的是**出口翻译**，不负责**入口把关**—— 入口把关的是 `CaseCreate`

## 下周目标
W8 用 SQLite 替换现在的「内存 + CSV」两套数据源，解决重启丢数据；同时把 `requirements.txt` 的编码问题（UTF-16LE）一起改掉。

## 本周成果清单
- 代码：case_model.py / check_validate.py / crud_api.py / main.py / response_model.py / test_api_query.py
- 文档：README.md（完整项目说明）/ API.md / week7-Day6-测试记录.md
- 笔记：Day1-Day6 共 6 篇
- Git：W7 共 6 次提交，全部 push 到 main