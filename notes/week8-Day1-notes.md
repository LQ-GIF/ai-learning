# W8 Day1 学习笔记：SQLite 数据库
日期：2026/12/15

## 今日学习内容
- SQLite 建表：SQLite 创建表的命令为 `CREATE TABLE`，其后跟着表的唯一的名称或标识，也就是表名；如果新建表时已存在同名表，SQL 通常会报错，因此，如果存在表格，要抑制错误并跳过创建表，可以使用`IF NOT EXISTS`
- SQLite 常用数据类型：
    - NULL：没有值
    - INTEGER：整数（布尔就用 0/1）
    - REAL：浮点数
    - TEXT：文本（日期时间也存这里，如 '2026-12-15 19:30:00'）
    - BLOB：二进制（图片、文件字节）

    **SQLite 不检查类型名，`BOOL` / `DATE` 能写但不代表它是类型，实际存进去还是 text 或 integer**

- 自增主键：在 `id INTEGER PRIMARY KEY AUTOINCREMENT` 这行命令中，`PRIMARY KEY` 表示该列中的值是唯一的，这些值可用于提取他们对应行的信息，这就是主键；`AUTOINCREMENT` 则表示每插入一行，该值会自动填充并递增，这就是自增；并且创建好的数据被整行删除后，其主键不会被复用，这就是主键的唯一性

## 知识点对比表

| 对比 | 左边 | 右边 | 关键 |
|---|---|---|---|
| 存储形态 | CSV：纯文本，一行一条，仅靠逗号分隔 | SQLite：二进制 .db，一个文件装整库 | CSV 用记事本就能打开；SQLite 必须用工具或代码查看 |
| 读写方式 | CSV：用 csv 模块把整个文件读进内存，再用 Python 过滤 | SQLite：把条件交给 SQL，由数据库先筛选再返回 | 数据量一大，CSV 全读进内存就慢，这是它先被替换掉的原因 |
| SQLite 与 JSON 文件 | JSON 是嵌套结构 | SQLite 是表格 | JSON 靠列表索引来提取数据，无法用 `WHERE` 查询，数据发生变动时，索引也会改变；SQLite 靠主键提取数据，主键具有唯一性，数据发生变动时，主键不会随着数据的变动发生改变 |
| 主键 | CSV：没有编号机制，靠你在代码里写 next_id() 自己计算 | SQLite：INTEGER PRIMARY KEY AUTOINCREMENT 自动发号且不复用 | W8 Day6 更换数据源时，next_id() 可以整个删掉 |

## 今天写的代码
- `projects/week8/schema.sql`：
    ```
    CREATE TABLE IF NOT EXISTS cases (
        id         INTEGER PRIMARY KEY AUTOINCREMENT,   -- 唯一合法写法；号发出去不回收
        name       TEXT    NOT NULL,                    -- 案例名不能空
        location   TEXT    NOT NULL,                    -- 城市不能空
        case_type  TEXT    NOT NULL,
        area       INTEGER,                             -- 不加 NOT NULL：CSV 里就有一条空面积
        created_at TEXT    NOT NULL DEFAULT (datetime('now', 'localtime'))
        -- 时间只能当文本存（SQLite 没有日期类型）；localtime 是转本地时区，不加会差 8 小时
    );

    ```
- `projects/week8/init_db.py`
    ```
    conn = sqlite3.connect(DB_PATH, timeout=10)
    try:
        conn.executescript(SQL_PATH.read_text(encoding="utf-8"))  # 一次跑多条 SQL
        conn.commit()
    finally:
        conn.close()   # 必须关：不关就占着文件，下次跑就是 database is locked

    ```

## 遇到的问题
- 问题 1：
    - 详情：在运行 init_db.py 程序时，终端报错说数据库被锁定
    - 原因：在运行前，用 DB Browser 打开了 cases.db 表格，没有关，导致该表格一直被 DB Browser 占用，Python 程序调用不了，所以报错
    - 解决方法：关掉 DB Browser，释放 cases.db 表格
- 问题 2：
    - 详情：在运行 id_test.py 程序时，终端报错说表中没有名为 case_type 的列
    - 原因：在 schema.sql 文件中的建表命令中，case_type 的列名拼写错误，写为了 caes_type，故新建的表没有 case_type 的列
    - 解决方法：删表重建
- 问题 3：
    - 详情：把 `cases` 表里的数据全部删掉，重新插入三条，id 却是 5、6、7，而不是 1、2、3
    - 原因：SQLite 里除了我自己建的表，还有一张系统表 `sqlite_sequence`，专门记 “号发到第几了”。`DELETE FROM cases` 只删数据，不动这张表，所以下一个号接着往下发
    - 解决方法：`DELETE FROM cases` 之后再执行 `DELETE FROM sqlite_sequence WHERE name = 'cases'`，号才归零；把这一行补进 `id_test.py` 后，脚本连跑三遍结果都一致

## 没搞懂的地方
- schema.sql 文件中写的创建表格的命令目前只做到了了解和稍微看懂的程序，想要自己熟练的写出来还是有点难度

## 今天的收获
- 真正意义上了解了自增主键的工作逻辑和原理
- 第一次创建了一个 SQLite 表格，终于明白建表只是画模板，数据要另插