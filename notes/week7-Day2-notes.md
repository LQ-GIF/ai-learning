# W7 Day2 学习笔记：Pydantic
日期：2026/12/08

## 今日学习内容
- Pydantic：一个 Python 数据“检查、校验与解析”工具
- BaseModel：Pydantic 提供的一个类，作用是当作 “检查清单” 的模板。用法是让 `CaseCreate` 继承它 ——`class CaseCreate(BaseModel)`，不是 “调用”。继承之后，类里每写一行 `字段名: 类型`，就是在清单上登记一项 “必须有这个数据、且必须是这个类型”。FastAPI 收到 POST 请求后，会拿这张清单自动检查请求体。
- Field：为 BaseModel 检查清单中的每一个需要检查的数据制定较为详细的检查规则，这就意味着被 POST 的数据不仅要符合 BaseModel 制定的数据类型，还要符合 Field 制定的数据检查规则
- 422 是怎么来的：检查由 Pydantic 做，422 由 FastAPI 返回，这是两件事。数据不合格时，Pydantic 抛出的是 Python 异常 `ValidationError`—— 在 `check_validate.py` 里直接调用模型就能看到，屏幕上并没有任何状态码。是 FastAPI 接住这个异常，把它翻译成 `{"detail": [...]}` 响应体，再配上 422 状态码发出去。
  另外 Pydantic 会把所有错误一次性报完：`CaseCreate(name="楼")` 报 3 个错误 = name 太短 1 个 + location 缺失 1 个 + case_type 缺失 1 个。这也是为什么 422 的 `detail` 是个数组。
- `...` 和 `= None` 的区别：
    - `...`：为必填项，且该项要符合 Field 制定的数据检查规则
    - `= None`：为可选项，可填可不填，不填就返回 None

## 知识点对比表（GET vs POST）

| 对比项 | GET | POST |
|---|---|---|
| 功能逻辑 | 读取数据，并将其显示在浏览器上，本质上不做数据传输 | 将数据传输到服务端中，但传输的数据不会在浏览器中显示 | 
| BaseModel 依赖 | 否 | 是 |
| 约束方式 | 数据从 URL 路径和查询参数来；返回类型标注只给编辑器和读代码的人看，FastAPI 运行时不检查返回值（返回类型不符也不会报错）。要校验返回值得上 `response_model`，Day4 学 | 数据从请求体来，由 BaseModel 检查清单 + Field 的详细规则在函数执行前校验；不合格时 FastAPI 返回 422 和具体报错信息 |

更正 GET 的约束方式（Day4 实测）：返回类型标注会被 FastAPI 当作隐式 response_model 参与运行时校验，不符就 500。显式写 `response_model=` 优先级更高。

## 今天写的代码
- projects/week7/main.py（cases）：在 app 这个实例上搭建了一个名为 cases，功能为 POST 的窗口
- projects/week7/case_model.py：为 cases 这个窗口制定较为详细的检查清单
- projects/week7/check_validate.py：测试脚本，测试 cases 这个窗口的功能是否能正常运行，且 case_model.py 中制定的数据检查清单是否有效

## 遇到的问题
- 现象：直接在浏览器地址栏访问 `http://127.0.0.1:8000/cases`，提示 “方法不允许”
- 原因：地址栏回车发的是 GET 请求，而 `/cases` 只注册了 `@app.post`
- 解决：改用 `/docs` 页面或 requests 脚本发 POST；这个地址本来就不接受 GET
- 补充：405 和 404 不一样 ——404 是地址不存在，405 是地址在、但这个动作不提供

## 没搞懂的地方
今天学习的这个 POST 操作是将数据传输到浏览器中，但是我刚刚试着访问了一下 http://127.0.0.1:8000/cases，数据并没有在这个浏览器中显示，且还告诉我 "方法不允许"，对此我延伸出以下问题
    - 上传的数据都到哪里去了
    - 这些数据该在哪使用，怎么使用

结论：
    - 上传的数据跑哪去了：目前哪儿都没存。`create_case` 只把收到的数据放进返回值发回去，函数结束就丢了，既没写文件也没写数据库。要真留住，得等 W8 用 SQLite 写 `INSERT INTO`。
    - 数据该在哪用：在客户端用。真实链路是 前端表单提交 → POST 请求体 → 服务端校验 → 数据库。浏览器地址栏属于客户端那一侧，所以敲它只会发 GET，看不到传进去的数据。

## 今天的收获
- 对 Pydantic 有了一定的了解
- 学习了新的操作 POST
- 了解了 BaseModel 和 Field 这两个类的功能，BaseModel 负责制定检查清单的基础大纲和框架，Field 负责填补检查清单的细节


