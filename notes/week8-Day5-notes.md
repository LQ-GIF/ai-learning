# W8 Day5 学习笔记：索引和 ER图
日期：2026/12/26

## 今日学习内容
- 今天的主要内容是为已有表格建立索引，然后用工具测试表格再有索引和无索引两种状态下的搜索速度，并进行比对，以此得出索引对于 SQL 表格搜索速度的提升。另外还为表格新增 "province" 列,并做数据迁移，最后把表之间的关系画为 ER 图，并了解了表设计的三条规矩（三大范式）。
- 建立索引

    | 语法 | 功能 | 示例 | 具体作用 |
    |---|---|---|---|
    | CREATE INDEX | 单列索引 | CREATE INDEX idx_name ON cases(name) | 是一个只基于表的一个列上创建的索引 |
    |  | 组合索引 | CREATE INDEX idx_name_type ON cases(name, case_type) | 是基于一个表的两个或多个列上创建的索引 |
    | CREATE UNIQUE INDEX | 唯一索引 | CREATE UNIQUE INDEX idx_name ON cases(name) | 使用唯一索引不仅是为了性能，同时也为了数据的完整性。唯一索引不允许任何重复的值插入到表中 |

- 数据迁移

    | 语法 | 功能 | 示例 | 具体作用 |
    |---|---|---|---|
    | ALTER TABLE ... RENAME TO... | 重命名 | ALTER TABLE cases RENAME TO new_cases | 将表格名从 "cases" 改为 "new_cases" |
    | ALTER TABLE ... ADD COLUMN... | 新建列 | ALTER TABLE cases ADD COLUMN province TEXT | 在 cases 表中新建名为 province 的列，该列数据类型为文本 |

- 三大范式
    - 第一范式（1NF）：一个格子只放一个值。
    - 第二范式（2NF）：别让某一列只依赖主键的 "一半"。
    - 第三范式（3NF）：别让一列依赖另一个非主键列。

    三大范式详细内容 --> （https://www.cnblogs.com/yufeng0903/p/21962224）

## 知识点对比表：
| 对比项 | 没有索引 | 有索引 | 我的理解 |
|---|---|---|---|
| 执行计划 | SCAN cases（从头翻到尾） | SEARCH ... USING INDEX（直接翻到那页） | 索引 = 书后面的关键词页码表 |
| 精确找一条 name（2 万行） | 0.584 ms | 0.016 ms | 快约 36 倍，因为只要一行 |
| 按城市找「杭州」 | 4.281 ms | 3.852 ms | 几乎没变，因为命中 4000 行（五分之一） |
| 按城市只数条数 | 0.702 ms | 0.123 ms | 快约 6 倍，COVERING INDEX 只翻目录不回原表 |

| 对比项 | 做法 A | 做法 B | 结论 |
|---|---|---|---|
| 加列 | ALTER TABLE ADD COLUMN | — | 只改结构，老行全是 NULL，必须再 UPDATE 回填 |
| 城市名存哪 | 直接存 "杭州"（有意的冗余） | 单独建 cities 表 + city_id | 严格 3NF 是 B，但查案例要多连表；数量小选 A 更省事，只要写法统一 |

## 今天写的代码
- `projects/week8/index_test.py`：

```python
# 看数据库打算怎么查（不执行，只出计划）
def plan(conn, sql, params=()):
    return conn.execute("EXPLAIN QUERY PLAN " + sql, params).fetchall()[0][-1]

# 跑 20 次取平均，单次太短测不准
def bench(conn, sql, params=(), times=20):
    ...

# 迁移：加列（老数据变 NULL）→ UPDATE 回填
conn.execute("ALTER TABLE cases ADD COLUMN province TEXT")
conn.execute("UPDATE cases SET province = '浙江' WHERE location = '杭州'")

# 幂等建索引：跑第二遍不报错
conn.execute("CREATE INDEX IF NOT EXISTS idx_cases_name ON cases(name)")
```

## 遇到的问题
- 问题1：建了索引，按城市查却没变快
    - 现象：有索引 3.852 ms，无索引 4.281 ms，几乎一样，跟预期相反。
    - 原因：2 万行里杭州占五分之一，走索引找到起点后，这 4000 行还得一条条读出来，省下的只是 “找位置” 的时间。
    - 解决：接受这个结论并写清判据 —— 索引擅长找 “很少的几行”，命中比例高就没优势。

- 问题2：加完列，老数据全是空
    - 现象：`ALTER TABLE ... ADD COLUMN province` 成功，但查出来 `province` 全是 `None`。
    - 原因：加列只改表结构，不回头补历史行。
    - 解决：写一条 `UPDATE cases SET province = '浙江' WHERE location = '杭州'` 回填，再用 `SELECT ... LIMIT 3` 抽查。

- 问题3：第二次运行报错
    - 现象：`duplicate column name: province`（加列重复）；`index idx_name already exists`（索引导重复）
    - 原因：脚本不幂等，每次运行都无条件执行 ALTER / CREATE INDEX
    - 解决：索引用 `CREATE INDEX IF NOT EXISTS`；建索引前也可先 `PRAGMA index_list(cases)` 看有没有

## 没搞懂的地方
- 既然索引能加速，为什么数据库不自动给每一列都建？
### 结论
- 索引的性能的取决于表格数据量、单个数据在表格中出现的次数等因素，例如表格 cases 只有 9 行数据，有无索引对搜索速度的影响并不大，但表格 bench 有 20000 行数据，如果没有索引，查找数据时就要从第一行开始找，这就是表格数据量对索引性能的影响；再例如表格 bench 中 location 列只有 ["杭州", "上海", "南京", "苏州", "宁波"] 这 5 个城市，那么平均下来每个城市在表格中对应有 4000 条数据，用索引虽然可以快速筛选出某一个城市的所有数据，但是要在其中精确找到那条你需要的数据，还是要从这 4000 条数据中一条条筛选，这种情况下索引对于搜索速度的增加就显得微乎其微了，这就是单个数据在表格中出现的次数对索引性能的影响。另外，索引还有一个副作用，因为写入数据的同时还要同步维护每一份索引，所以表格中的索引越多插入越慢、还占空间。

## 今天的收获
今天学习了索引相关的知识，最大的收获就是：不是在表格中加了索引，搜索速度就会变快，它只管 “找得准不准”，不管 “拿得多不多”；另外第一次意识到改表结构要自己搬数据，`ALTER` 不会替你补。