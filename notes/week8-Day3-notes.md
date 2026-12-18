# W8 Day1 学习笔记：UPDATE 于 DELETE
日期：2026/12/17

## 今日学习内容
- SQLite 常用操作补充：

    | 操作 | 语句 | 常用写法 |
    |---|---|---|
    | 更新 | UPDATE | UPDATE cases SET area = 200 () WHERE id = 1 (将 id 为 1 的数据中的 area 改为 200)|
    | 删除 | DELECT | DELECT FROM cases WHERE id = 1 (删除 id 为 1 的数据) |
    | 统计 | COUNT(*) | SELECT COUNT(*) FROM cases (统计 cases 表中数据的行数，`*` 改为指定列名，则统计的是该列的数据量，数据为 NULL 不在统计范围内，自动跳过) |
    | 获取所有查询结果 | fetchall | cur.execute("SELECT id, name, area FROM cases").fetchall() (获取全部查询结果，并装进一个列表里) |
    | 获取单个查询结果 | fetchone | cur.execute("SELECT id, name, area FROM cases").fetchone() (获取单个查询结果) |

- 注意事项：
    - 使用 UPDATE / DELETE 时要先确认待处理数据的 id
    - 使用 UPDATE / DELETE 时，一定要加 WHERE 和约束条件，否则这两个操作会对全表进行修改
    - rollback 可以将没提交的修改全部撤回
    - rowcount 可以检测改动数据的数量，可以利用 rowcount 的机制设置约束，配合 rollback 回滚，修改数据的数量一旦出错，自动撤回修改

## 知识点对比表

| 对比 | 左边 | 右边 |
|---|---|---|
| 功能 | UPDATE / DELETE：对已有数据进行修改/删除 | INSERT：创建新数据 |
| 内容 | UPDATE：对指定数据进行修改 | DELETE：删除指定数据 |
| WHERE | 有：UPDATE / DELETE 只处理满足约束条件的数据 | 没有：UPDATE / DELETE 将对全表格数据进行修改/删除 |

## 今天写的代码
- `projects/week8/update_delete.py`：针对插入的三条数据，写了修改和删除两项功能，并设置了 except 进行兜底

## 遇到的问题
无

## 没搞懂的地方
`rollback` 撤的是哪一步？

## 今天的收获
- 该数据前一定要检查数据 id 是否正确
- 对数据进行处理时，优先用数据 id 作为约束条件提取数据


    