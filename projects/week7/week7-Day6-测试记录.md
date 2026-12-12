# W7 Day6 接口测试记录

测试时间：2026-12-12
服务：uvicorn response_model:app --reload
测试方式：Swagger /docs，第 9 条用浏览器地址栏

| # | 接口 | 输入 | 期望 | 实际 | 结论 |
|---|---|---|---|---|---|
| 1 | GET /cases | 无参 | 200，8 条 | 8条齐全 | 通过 |
| 2 | GET /cases | city=杭州 | 200，4 条 | 4条齐全，且全部符合条件 | 通过 |
| 3 | GET /cases | case_type=文化 | 200，2 条 | 2条齐全，且全部符合条件 | 通过 |
| 4 | GET /cases | min_area=800 | 200，3 条 | 3条齐全，且全部符合条件 | 通过 |
| 5 | GET /cases | keyword=馆 | 200，3 条 | 3条齐全，且全部符合条件 | 通过 |
| 6 | GET /cases | city=杭州 + case_type=办公 | 200，1 条 | 1条齐全，且符合条件 | 通过 |
| 7 | GET /cases/8 | 8 | 200，单条办公楼 | 1条齐全，且符合条件 | 通过 |
| 8 | GET /cases/999 | 999 | 404 + 中文提示 | 提示正确 | 通过 |
| 9 | GET /cases/abc | abc（地址栏） | 422 int_parsing | 提示正确 | 通过 |
| 10 | POST /cases | 完整四项 | 201 | 状态码正确 | 通过 |
| 11 | POST /cases | 不填 area | 201，area 为 null | 状态码及返回内容正确 | 通过 |
| 12 | POST /cases | 缺 location | 422 missing | 提示正确 | 通过 |
| 13 | POST /cases | area=-1 | 422 greater_than | 提示正确 | 通过 |
| 14 | POST /cases | name=楼 | 422 string_too_short | 提示正确 | 通过 |
| 15 | PUT /cases/5 | 改名字和面积 | 200，内容变了 | 状态码与内容符合预期 | 通过 |
| 16 | PUT /cases/999 | 999 | 404 | 提示正确 | 通过 |
| 17 | PUT /cases/5 | area=-1 | 422 greater_than | 提示正确 | 通过 |
| 18 | DELETE /cases/3 | 3 | 204，无响应体 | 状态码正确且无响应体 | 通过 |
| 19 | DELETE /cases/3 | 3 再来一次 | 404 | 提示正确 | 通过 |
| 20 | GET /cases/export | 无参 | 200，text/csv，能下载 | 文件正常下载且内部数据正确 | 通过 |
| 21 | GET /cases/export | city=杭州 | 200，4 条 | 文件正常下载，在 POST 测试中上传一条符合要求的杭州案例，故出现 5 条，判定功能正常 | 通过 |


## 结论
- 通过：21 / 21
- 未通过项及原因：无
- 未覆盖项：待定
