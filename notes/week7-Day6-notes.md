# W7 Day6 学习笔记：更新建筑案例 API 工具（优化数据源，并新增修改、删除两个接口）
日期：2026/12/12

# 今日学习内容
- 对建筑案例 API 工具进行优化和更新新的功能
    - 合并数据源：在建筑案例 API 工具的初始版本中，POST 创建的新数据存储在 CASES 列表中，而 GET 调用的数据源是 W5 的 cases.csv 文件，形成了两个独立的数据源，致使该版本工具的 POST 和 GET 功能没有联动，在更新版本后，将两个独立的数据源进行合并，程序开始运行时，将 cases.csv 文件中的案例数据导入到 CASES 列表中，POST 创建的新案例信息会跟随在 cases.csv 文件中导入的案例后面，GET 不仅能查询 cases.csv 文件中的初始案例，也能查询 POST 创建的新案例，不过在程序重新启动后，POST 创建的新案例便会消失，这是数据源本身的功能局限性，目前已知的最合适的方案为，在 W8 学习阶段，将数据源替换为 SQLite 数据库
    - 新增 PUT、DELETE 和导出数据文件功能：
        - PUT：通过案例 ID 来定位对应的案例信息，并对其进行修改
        - DELETE：同样通过案例 ID 来定位对应的案例信息，并将其删除，该功能正常运行时返回的状态码为 204，并且不返回任何内容
        - 导出数据文件：将符合条件的数据导出为 CSV 文件

# 知识点对比表（新旧版本对比）

| 对比项 | 改之前 | 改之后 |
|---|---|---|
| 数据存哪 | CSV 文件 + 内存列表两套 | 只有内存一套，启动时从 CSV 装 |
| id 怎么给 | len(CASES)+1 | max(id)+1 |
| 列表里装什么 | 字典 dict | 对象 CaseOut |
| 改 / 删 | 没有 | PUT / DELETE |

## 今天写的代码
- `projects/week7/response_model.py`：在程序原基础上对数据源进行合并优化，将通用筛选逻辑抽离并封装为函数 filter_cases；重新定义 ID 赋予逻辑，并写为 next_id 函数；新增了 PUT（update_case）、DELETE（delete_case）以及导出数据文件（export_cases）三个功能

## 遇到的问题
- 问题 1：POST 返回 201，GET 却查不到
    - 现象：`POST /cases` 返回 `201`、`id: 1`，`GET /cases` 还是 8 条，搜不到 “测试新案例”
    - 原因：`GET` 每次读 CSV 文件，`POST` 往内存 `CASES` 里塞，是两套数据
    - 解决：启动时把 CSV 一次性装进 `CASES`，之后所有读写只碰内存
    - 我原来以为是：POST 没写进去。实际是：两套数据各记各的
- 问题 2：VS Code 在 `CASES.append(record)` 上画红线
    - 现象：`Argument of type "dict[str, Any]" cannot be assigned to parameter "object" of type "CaseOut"`
    - 原因：`CASES` 改成 `list[CaseOut]` 后只接受对象，`create_case` 还在塞字典
    - 更值得注意的是：这不只是红线，还会真的报 500：`GET /cases?city=杭州` 报 `AttributeError: 'dict' object has no attribute 'location'`，而 `GET /cases` 不带参数看起来完全正常
    - 解决：`new_case = CaseOut(id=next_id(), **case.model_dump())`
    - 收获：类型标注不改变运行，但能提前发现三小时后才会出现的 500
- 问题 3：只迁一半时，带筛选的查询会 500
    - 现象：`GET /cases` 无参返回 200、看起来完全正常，但 `GET /cases?city=杭州` 报 500
    - 原因：`CASES` 已改成 `list[CaseOut]`，但 `create_case` 还在往里塞字典；
      无参查询不访问任何属性所以不报错，一带筛选就走到 `c.location`，字典没有这个属性
    - 解决：`CaseOut(id=next_id(), **case.model_dump())` 当场把字典转成对象
    - 收获：接口"看起来正常"和"真的正常"是两件事，不覆盖的路径等于没测

## 没搞懂的地方
- 今天代码中导入的 io 模块是干什么的
- Response 这部分知识虽然看过了文档，但文档里的好多专业术语我看不到，导致这部分内容我还是不太懂

## 今天的收获
通过今天的学习，让我认识到了有一个稳定且持久的数据库的重要性，更重要的是 pytest，他能在重新运行前就把问题排查出来，将隐患扼杀在摇篮中
     
