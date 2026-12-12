# 建筑案例 API v2.0
- 启动方式：`uvicorn response_model:app --reload` （注：运行该命令前需要将工作文件夹定位到 API 程序文件所在的文件夹）
- 交互文档：http://127.0.0.1:8000/docs

## 接口一览

| 方法 | 路径 | 说明 | 成功状态码 |
|---|---|---|---|
| GET | /cases | 按条件筛选案例 | 200 |
| GET | /cases/{case_id} | 查单条 | 200 |
| GET | /cases/export | 导出 CSV | 200 |
| POST | /cases | 新建案例 | 201 |
| PUT | /cases/{case_id} | 整条替换 | 200 |
| DELETE | /cases/{case_id} | 删除 | 204 |

## 查询参数（GET /cases 与 GET /cases/export 通用）

| 参数 | 类型 | 必填 | 说明 |
|---|---|---|---|
| keyword | string | 否 | 案例名包含该词 |
| city | string | 否 | 城市完全相等 |
| case_type | string | 否 | 类型完全相等 |
| min_area | int | 否 | 面积 ≥ 该值 |

## 错误响应

| 状态码 | 什么时候出现 | 响应样子 |
|---|---|---|
| 422 | 参数类型不对 / 缺必填字段 | `{"detail": [...]}` |
| 404 | 编号不存在 | `{"message": "案例 9 不存在，请检查编号"}` |
| 500 | 数据格式与检测清单规定格式对不上 | 客户端出现 `Internal Server Error`，终端显示详细报错信息 |

## 已知限制（第一版）
- 数据存在内存里，**服务重启后新增/修改/删除全部丢失**，会从 CSV 重新载入原始 8 条
- 单进程，多人同时改会有覆盖问题
- 下一阶段（W8）改用 SQLite 解决以上两条
