# W7 建筑案例 API（第一版）

## 项目介绍
- 基于 W5 建筑案例命令行工具升级的 API 版本，其功能包括新建案例、按条件 / ID 筛选案例、修改案例信息、删除案例以及导出指定案例
- 本项目有 8 条初始数据：
    - 数据来源：projects/week5/building_case_tool/cases.csv

## 环境要求
Python 3.13 + 已安装 requirements.txt 里的依赖（fastapi / uvicorn / pytest）

## 运行步骤（三步）
1. 在仓库根目录激活虚拟环境：.venv\Scripts\Activate.ps1
2. **必须先进入 week7 目录**：cd projects\week7
3. 启动服务：uvicorn response_model:app --reload

看到 Uvicorn running on http://127.0.0.1:8000 就是成功。

## 使用方法
浏览器打开 http://127.0.0.1:8000/docs 可以测试该 API 程序的所有接口。
接口清单、参数、错误码、字段说明见同目录 API.md。
如需关闭服务运行，在终端按 `Ctrl + C` 即可

## 测试文件使用方法
在 projects\week7 目录下：python -m pytest test_api_query.py -v
预期 12 passed。

## 项目结构
```
week5/
└── building_case_tool
    └── cases.csv            # 初始数据来源
week7/
├── API.md                   # API 接口文档
├── response_model.py        # 项目主程序
├── case_model.py            # BaseModel 检查清单（用于检测新建数据是否符合要求）
├── test_api_query.py        # 测试文件
├── week7-Day6-测试记录.md    # 程序测试记录
└── README.md                # 本项目使用说明文档
```

## 已知限制
- 本项目采用数据源方式存储上传数据，上传数据仅在当前使用轮次有效，新增 / 修改只发生在内存里，`cases.csv` 文件本身不会被改动，目前无法做到长期有效的存储数据，在 W8 阶段将会上线 SQLite 数据库，可以有效解决该问题
- 没有用户登陆和权限管理系统（切勿将重要信息上传，避免造成损失）

## 许可证
本项目仅用于个人学习，不提供任何形式的担保
