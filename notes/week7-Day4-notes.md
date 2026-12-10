# W7 Day4 学习笔记：响应模型 + 状态码 + HTTPException
日期：2026/12/10

## 今日学习内容
- 响应模型-返回类型：先用 BaseModel 定义一个"对外能看什么"的类（比如 CaseOut），再把它填进路径操作装饰器的 response_model 参数（response_model=CaseOut）。
  这个参数干两件事：
    ① 按清单过滤，清单里没写的字段（比如 internal_note）直接扔掉；
    ② 按清单补齐，清单里有默认值的字段就算函数没返回也会自动补上。
  注意"继承"只发生在 class 子类(父类) 这一处，参数、装饰器都不叫继承。
- 响应状态码：和声明响应模型的方式一样，在路径操作装饰器里用 status_code 参数声明这个接口成功时返回什么码（status_code=status.HTTP_201_CREATED 表示"新建成功"）。状态码是给程序看的，人看的是响应体里的提示语。
- 处理错误：需要向客户端返回 HTTP 错误响应时用它。它是 Python 异常，所以只能 raise 不能 return——return 出去的是异常对象，FastAPI 会拿它去序列化，Pydantic 不认识这个类型，抛 PydanticSerializationError，最后变成 500。另外常规项目里 HTTPException 不写在业务层，常用做法是注册一个异常处理器（@app.exception_handler(自定义异常类)）统一翻译成响应。注意 handler 只接住"注册过的类型"，没注册的（比如随便一个 ValueError）照样 500，handler 一点反应都没有。
## 知识点对比表

| 对比项 | CaseCreate | CaseOut |
| --- | --- | --- |
| 作用 | 对**进来**的数据做检查，全部符合要求才放行 | 对**出去**的数据做检查，清单外的字段扔掉，有默认值的补齐 |
| 怎么用上 | 写在函数参数的**类型标注**上：`case: CaseCreate` | 写在装饰器的**参数**上：`response_model=CaseOut` |
| 创建方式 | 通过继承 BaseModel 得到 | 通过继承 BaseModel 得到 |
| 不合格时 | **422**，响应体带 detail 数组，说明哪一项不对、错在哪 | **500**，响应体只有一句 Internal Server Error |
| 错在谁 | 客户端把数据传错了 | 服务端自己造出了不符合承诺的数据 |

## 今天写的代码
- `projects/week7/response_model.py`：新建的独立文件，没有改动 Day3 的 `crud_api.py`（那份留作对照）。把四个路由搬过来后加了三样东西：`CaseOut` 响应模型、`status_code=status.HTTP_201_CREATED`、以及 `CaseNotFoundError` + `@app.exception_handler` 自定义异常处理器，用于**向客户端返回**人能看懂的提示。
- `projects/week7/case_model.py`：未修改，今天由 `response_model.py` 直接 `from case_model import CaseCreate` 复用。

## 遇到的问题
- 详情：测试时把 HTTPException 直接 return 出去，接口返回 500（期望是 404 + 自己写的提示语），改了好几次都没解决。
- 原因：HTTPException 是异常类型，只能用 raise 抛出。return 出去的是异常**对象**，FastAPI 拿它当返回值去序列化，Pydantic 不认识这个类型 → 抛 PydanticSerializationError → Starlette 兜底返回 500。所以响应体里只有一句 Internal Server Error，真正原因只在终端 traceback 里。
- 解决方法：把 return 改成 raise。
- 补充（这次的根子）：我为了 mypy 不提示，把返回标注写成了 `dict[str, object] | object`，结果把报错藏得更深。改成 raise 之后标注收回到 `dict[str, object]` 就正常了——raise 的类型是 Never，天然满足任何返回标注。


## 没搞懂的地方
AI 说 response_model 不能当作安全边界，我想知道为什么
### response_model 为什么不能当安全边界？
- **原因1**：它只过滤"返回字典/模型"这一种情况。`return JSONResponse(...)` 直接绕过，字段原样泄露（已实测）。
- **原因2**：现实项目里下载文件、重定向、流式输出（SSE）都返回 Response，只要有一个分支走了 Response，那一次的过滤就没了。
- **原因3**：数据在服务端是完整存在的（内存、日志、异常栈、数据库都看得见），response_model 只裁掉了"HTTP 响应体"这一个出口。
- **我的理解**：它是发货前的检查员，不是仓库的门锁。门锁是数据模型本身——不该给外部看的东西，就别放进要对外的那批数据里。等 W8 换 SQLite 时就要决定：internal_note 是存一张表，还是干脆不存。


## 今天的收获
- 弄清楚了检查清单在不同位置时产生的检查效果不同
- 将一个虚拟的错误提示变成了真正的错误提示
- 用类把"对外能看什么"固定下来，比在每个 return 前面手写删字段可靠