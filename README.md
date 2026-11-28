# 非遗手工艺传承工作台

手工艺传承人、学徒和技艺保护专员共同管理技艺图谱、传承档案与作品认证，确保每一项非遗技艺有完整的师徒传承与作品记录。

这是一个前后端分离的管理平台：前端 Vue 3 + Vite + TypeScript，后端 FastAPI（Python）。
两边各自独立启动，前端 dev server 已关掉自动打开页面，启动后按终端打印的地址手工打开。

## 目录结构

```text
.
├── frontend/                 Vue 3 + Vite + TypeScript 前端
│   ├── src/views/WorkbenchView.vue|tsx  全部模块共享工作台
│   ├── src/data/modules.ts              18个业务模块配置
│   ├── src/api/              统一请求封装
│   └── vite.config.ts        dev server 配置（open: false）
├── backend/                  FastAPI（Python） 后端
│   ├── app/routers/resource.py  通用查询/导出/登记/动作接口
│   ├── app/services/<key>.py    每个模块独立领域逻辑
│   ├── app/services/base.py     共享服务骨架
│   └── app/store.py          内存数据仓库与示例数据
├── .gitignore
└── docker-compose.yml
```

## 启动

### 后端

```bash
cd backend
python3 -m venv .venv && .venv/bin/pip install -r requirements.txt
./run.sh
```

健康检查：`curl http://127.0.0.1:8000/api/health`

### 前端

```bash
cd frontend
npm ci
npm run dev
```

前端默认监听 `http://127.0.0.1:5173/`，dev server 不会自动打开浏览器，
需要自己访问。`/api` 由 vite 代理到后端 `http://127.0.0.1:8000`。

## 业务模块

| 模块 | 目录 | 业务对象 | 主要字段 |
| --- | --- | --- | --- |
| 技艺分类 | `craft_category` | 技艺门类 | 门类名称、所属级别、申报批次 |
| 传承人档案 | `artisan` | 传承人 | 姓名、技艺方向、传承谱系 |
| 学徒培养 | `apprentice` | 学徒 | 学徒姓名、拜师日期、学习阶段 |
| 技艺图谱 | `skill_card` | 技艺卡片 | 技艺名称、工艺流程、核心原料 |
| 原材料管理 | `raw_material` | 原料批次 | 原料名称、产地来源、采购日期 |
| 工具器械 | `tooling` | 工具 | 工具名称、制作材质、维护周期 |
| 传习所管理 | `workshop` | 传习所 | 场所名称、所在地区、容纳人数 |
| 培训方案 | `training_plan` | 培训计划 | 课程名称、授课师傅、培训周期 |
| 教学资格 | `teaching_qualification` | 教学资格 | 资格编号、持有人、技艺门类、资格类型 |
| 代授权限登记 | `substitute_authorization` | 代授权限/课程代授凭证 | 授权编号、授权人、代课人、技艺门类、班次名称、授课时段 |
| 代课授课记录 | `substitute_teaching_session` | 实操场次 | 记录编号、实际授课者、授权人、期次、签到状态 |
| 作品创作 | `creation_work` | 作品 | 作品名称、所用技艺、创作周期 |
| 作品认证 | `authentication` | 认证 | 认证类型、评审专家、认证日期 |
| 展览策划 | `exhibition` | 展览活动 | 展览主题、展出地点、展期起止 |
| 资助经费 | `grant_fund` | 经费申请 | 申请项目、资助来源、获批金额 |
| 田野调查 | `field_survey` | 调查记录 | 调查地点、调查日期、访谈对象 |
| 数字化采集 | `digitization` | 数字资源 | 资源类型、采集设备、分辨率规格 |
| 出版成果 | `publication` | 出版物 | 出版物名称、编著者、出版社 |
| 知识产权 | `ip_right` | 权属登记 | 权利类型、权利人、登记日期 |
| 传承评估 | `evaluation` | 评估报告 | 评估对象、评估周期、评分结果 |
| 濒危抢救 | `emer_rescue` | 抢救项目 | 濒危等级、抢救方案、实施团队 |

## 课程代授流水线

传承人档案只有技艺方向和传承谱系，代授约定通过「代授权限登记」入口登记，
培训方案再凭课程代授凭证决定谁可以代传承人开课。涉及三个模块：

- `teaching_qualification`：代课人在某技艺门类的教学资格（签发凭证前必须已认定）。
- `substitute_authorization`：代授权限登记与课程代授凭证，约定授权人、代课人、
  技艺门类、班次、时段；凭证只对约定范围有效。
- `substitute_teaching_session`：实操场次记录，实际授课者与授权人（委托归属）分开保留。

跨模块接口挂在 `/api/cross/substitute/*`：

| 接口 | 作用 |
| --- | --- |
| `POST /substitute/credential/issue` | 签发课程代授凭证，发出代课通知与签到许可 |
| `POST /substitute/request/submit` | 代课人提交接课请求（待确认，不发签到权限） |
| `POST /substitute/request/confirm` | 确认接课；无可用签到权限者驳回 |
| `POST /substitute/reassign` | 培训管理员改派：停用原凭证并为新代课人签发新凭证 |
| `POST /substitute/session/correct-instructor` | 授课人更正；已签到场次冻结、更正不生效 |
| `POST /substitute/session/signin` | 凭有效凭证签到，签到后冻结实际授课者 |
| `GET  /substitute/signin-permission` | 核对某场次当前谁持有可用签到权限 |
| `GET  /substitute/previous-period-teaching` | 回查上一期实际授课人与委托归属 |
| `POST /substitute/credential/bind-plan` | 培训方案绑定代授凭证 |

领域不变量（见 `backend/tests/test_substitute.py`）：

1. 凭证只对约定的技艺、班次和时段有效，跨时段查不到签到权限；
2. 同一实操场次同一时段最多一张「有效 + 开放签到权限」的凭证；
3. 已签到的代课活动冻结实际授课者，事后改派或更正都不能覆盖，驳回仍留痕；
4. 改派要求新代课人在本门类持有有效教学资格，原凭证停用、委托归属保留可回查。

## 约定

- 全部模块共享`frontend/src/views/WorkbenchView.vue|tsx`和一套资源路由。
- 每个模块仍保留独立`backend/app/services/<模块>.py`；纯前端保留
  `frontend/src/domain/<模块>.ts`，用于承载真实业务差异并维持36题位容量。
- 列表接口统一返回 `{ items, total, page, size }`，动作接口统一返回 `{ ok, message }`。
- 状态流转只允许在 `app/services` 里改，路由层不做业务判断。

领域：应用开发
子方向：web前端
