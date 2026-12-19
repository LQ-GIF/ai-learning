# W8 Day4 学习笔记：LIMIT、OFFSET 与 参数化防注入
日期：2026/12/19

## 今日学习内容
- SQLite 常用操作补充：

    | 操作 | 语句 | 常用写法 |
    |---|---|---|
    | 限制 | LIMIT | SELECT * FROM cases ORDER BY id LIMIT 5 OFFSET 0 (限制返回的行数为 5 行，从表格第 1 行开始)|
    | 起始行 | OFFSET | SELECT * FROM cases ORDER BY id LIMIT 5 OFFSET 3 (限制返回的行数为 5 行，从表格第 4 行开始) |

    注：在进行 LIMIT 和 OFFSET 操作时，一定要先执行 ORDER BY，数据库不保证不加排序时的返回顺序，若不加 ORDER BY，可能会出现重复或者漏掉的数据

- 多条件查询：
    多条件查询时，以 AND / OR 来连接每个查询条件
        - AND：同时满足
        - OR：满足一个
    注：当 AND 和 OR 同时存在时，程序先执行 AND，若需要先执行 OR，需要用括号将 AND 与 OR 分隔开
    例：`WHERE (location='上海' OR location='杭州') AND case_type='文化'`

- 参数化防注入
    在进行查询语言的编写时，使用参数化查询，将用户输入与 SQL 语句分离，避免用户输入被直接解析为 SQL 代码

## 知识点对比表
| 对比 | 左边 | 右边 |
|---|---|---|
| 查询逻辑 | AND：条件需同时满足 | OR：满足其中一个条件 |
| 优先级 | AND：先执行 | OR：后执行 |
| 限制内容 | LIMIT：限制返回的行数 | OFFSET：限制返回数据的起始行 |
| 数据安全性 | 字符串拼接：用户输入容易被解析为 SQL 命令，安全性较低 | 参数化：用户输入会被当成一整个字符串，不会改变原本的 SQL 查询语句，安全性较高 |

## 今天写的代码
- `projects/week8/filtered_query.py`：铺 9 条案例数据，用 WHERE 多条件 + LIKE 模糊 + LIMIT/OFFSET 分页查询，并用内存库演示 SQL 注入

关键几行：

```python
params.append(f"%{keyword}%")                     # 模糊查询：% 包住关键词，当成一个值传进去
sql += " ORDER BY id LIMIT ? OFFSET ?"            # 分页三件套，缺 ORDER BY 会重复或漏条
params += [per_page, (page_no - 1) * per_page]    # OFFSET 从 0 开始，页码从 1 开始
```

## 遇到的问题
- 详情：第一次运行时程序报错，报错原文类似 `sqlite3.OperationalError: near "casesWHERE": syntax error`
- 原因：拼接查询语句时 `sql += " WHERE " + ...` 两边没留空格，拼出来变成 `FROM casesWHERE ...`，数据库认不出 `casesWHERE` 这个表名
- 解决方法：在 `" WHERE "` 和 `" ORDER BY "` 前后都留空格                                                                         

## 没搞懂的地方
LIMIT 和 OFFSET 这两个命令实现的分页只是在显示效果方面吗，还是他们真的能对 SQL 表格实现真正意义上的分页

## 今天的收获
- 在使用 LIMIT 和 OFFSET 前一定要先 ORDER BY
- 编写查询语句时，用使用参数化查询的方式编写，一定不要用字符串拼接的方式编写

