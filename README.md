# 共享厨房预约系统（Shared Kitchen Reservation System）

一个面向校园的共享厨房在线预约管理系统。用户可以注册、查看厨房介绍、在线选择时段预约厨房、支付、取消预约、查看历史订单并对使用过的厨房发表评价。

> 本项目是从「原生 Servlet/JSP/JDBC」到「**Spring Boot 3 + Vue 3**」现代化技术栈升级的完整项目。两套版本的源码都保留在仓库中（旧版在 `src/project`、`web/`，新版在 `backend/`、`frontend/`）。**推荐使用新版（Spring Boot + Vue）**。

---

## ✨ 核心功能

| 模块 | 功能 | 新版后端落点（Spring Boot） | 新版前端落点（Vue 3） |
|------|------|------------------------------|------------------------|
| 用户 | 注册 / 登录 / 退出 / 修改邮箱 / 会话恢复 | `UserController` → `UserService` → `UserMapper` | `LoginView` / `RegisterView` / `UserView` + `stores/user.js` |
| 首页 | 轮播图 + 厨房卡片 + 新闻列表 | `HomeController` → `PlaceMapper` / `NewsMapper` | `HomeView` |
| 厨房介绍 | 厨房列表 + 单厨房详情 | `HomeController`（`/api/places`） | `IntroduceView` |
| 厨房预约 ⭐核心 | 选厨房/厨位 → 3 天 13 时段网格多选 → 实时算价 → 人数+联系方式 → 确认下单 | `BookController` → `BookService.ensurePlansAndItems` + `submitBook`（`@Transactional`） | `BookView` |
| 订单管理 | 我的预约列表 / 未付款订单支付 / 取消（软删除） | `ReserveController` → `ReserveService`（事务：改订单状态+释放时段） | `UserView`（我的预约 tab） |
| 评价 | 审核通过后 1-5 星评分 + 文字评价 / 防重复评价 | `ReviewController` → `ReviewService.addReview` | `UserView` 星级评价弹窗 |
| 安全链路 | 会话鉴权 / 防重复预约 / SQL注入安全 / 金额防篡改 | `HttpSession` + `@RequestBody` JSON 校验 / Service 层多层校验 / MyBatis 参数化 | Axios `withCredentials` + Pinia `fetchLoginStatus` 恢复登录态 |

---

## 🧱 技术栈

### 新版（推荐）

| 分类 | 技术 & 版本 | 在本项目中的具体落点（证据驱动） |
|------|-------------|-----------------------------------|
| 后端框架 | **Spring Boot 3.2.5** | 入口 `KitchenApplication`；内嵌 Tomcat 8081 |
| 数据库访问 | **MyBatis-Plus 3.5.5** | 9 个 `*Mapper` 继承 `BaseMapper`；分页插件 `MyBatisPlusConfig`；驼峰映射 `map-underscore-to-camel-case`；SQL 控制台日志 |
| 数据库 | **MySQL 8.0** | 库名 `project`；8 张实体表 + `reserve_item` 中间表 |
| JSON/工具 | **Lombok 1.18.30** | 9 个实体 `@Data`；统一返回 `Result<T>` |
| 前端框架 | **Vue 3.5 + Vite 8** | 入口 `src/main.js`；6 个页面组件 |
| UI 组件库 | **Element Plus 2.14** | `el-menu`/`el-form`/`el-card`/`el-table`/`el-dropdown`/`el-rate` 等 |
| 路由 | **Vue Router 5** | `router/index.js` 7 条路由；`beforeEach` 守卫拦截 `/book`、`/user` 需登录页 |
| 状态管理 | **Pinia 4** | `stores/user.js` 存登录用户；`fetchLoginStatus()` 从 cookie 恢复会话（刷新不掉线） |
| HTTP 客户端 | **Axios 1.7** | `api/request.js` 实例（`baseURL='/api'`, `withCredentials=true`，响应拦截器统一弹错误） |
| 自动化测试 | **Python 3 + pytest 9 + requests** | `tests/` 下 44 条用例，覆盖注册/登录/预约/取消/评价/权限隔离/SQL注入/边界 |

### 工程化链路（区别于入门项目）

```
浏览器请求进入
   │
   ▼
① Vue Router beforeEach 守卫 ──▶ 没登录→跳 /login?redirect=xxx
   │
   ▼
② Axios request 拦截器 ──▶ 自动带 JSESSIONID cookie（withCredentials: true）
   │
   ▼
③ Spring DispatcherServlet → ③.1 CorsConfig（允许 5173 跨域带 cookie）
   │
   ▼
④ @RestController 接收参数（@RequestBody JSON 绑定）
   │
   ▼
⑤ Service 层多层业务校验：登录态 / 参数完整性 / 金额真实值重算 / 时段状态 / 重复预约 / 权限归属
   │  └─ BookService.submitBook ──▶ @Transactional 事务（Reserve + ReserveItem + 时段状态更新原子化）
   │
   ▼
⑥ Result<T> 统一返回 │ 或 GlobalExceptionHandler 捕获异常 → 转 JSON 错误
   │
   ▼
⑦ Axios response 拦截器 ──▶ 成功放行 / 失败 ElMessage.error 弹提示
   │
   ▼
⑧ Pinia user store 更新 → 导航栏右上角头像+菜单自动响应
```

---

## 📁 项目结构

```
shared-kitchen-reservation-system/
├── backend/                         # 新版后端（Spring Boot）
│   ├── pom.xml
│   └── src/main/
│       ├── java/com/kitchen/
│       │   ├── KitchenApplication.java        # 启动类
│       │   ├── common/
│       │   │   ├── Result.java                # ⭐统一 API 返回 {success,code,msg,data}
│       │   │   └── GlobalExceptionHandler.java# ⭐全局异常→JSON，永不抛 500 页面
│       │   ├── config/
│       │   │   ├── CorsConfig.java            # ⭐允许 Vue 跨域带 cookie
│       │   │   └── MyBatisPlusConfig.java     # 分页插件
│       │   ├── controller/                    # 5 个 REST Controller（见下方 API 表）
│       │   ├── service/                       # 4 个核心 Service（含 @Transactional 事务）
│       │   ├── mapper/                        # 9 个 MyBatis-Plus Mapper（BaseMapper + 自定义查询）
│       │   └── entity/                        # 9 个数据库实体（@TableName + @TableField）
│       └── resources/
│           ├── application.yml                # 端口8081 / UTF-8 / MySQL 连接 / MyBatisPlus 配置
│           └── mapper/*.xml                   # 自定义复杂 SQL
├── frontend/                        # 新版前端（Vue 3 + Vite）
│   ├── package.json
│   ├── vite.config.js                        # ⭐ /api 代理到 8081，path alias '@'
│   ├── public/
│   │   └── image/                             # 静态图片（从旧 web/image 迁移，fore + place 共 21 张）
│   └── src/
│       ├── main.js                            # 应用入口，注册 Pinia/Router/ElementPlus+图标
│       ├── App.vue → layouts/ForeLayout.vue   # 页面布局：Navbar + 内容 + Footer
│       ├── components/
│       │   ├── AppNavbar.vue                  # ⭐右上角圆形头像+下拉菜单（已登录态）
│       │   └── AppFooter.vue
│       ├── api/                                # 6 个 Axios 接口封装（user/home/book/reserve/review/request）
│       ├── stores/user.js                     # ⭐Pinia 用户 store，登录态恢复
│       ├── router/index.js                    # ⭐路由 + 登录守卫
│       └── views/                             # 6 个页面：Home/Introduce/Login/Register/Book/User
├── tests/                           # 后端 API 自动化测试（Python + pytest）
│   ├── conftest.py                          # ⭐公共配置：BASE_URL=8081 + MySQL 直连辅助
│   └── test_*.py                             # 10 个测试文件，共 44 条用例
├── src/project/                     # 旧版后端（Servlet/JSP，保留作参照）
├── web/                             # 旧版前端（JSP，保留作参照）
├── tomcat-instance/                 # 旧版本地 Tomcat 运行目录（不上传 git）
└── .gitignore                       # 忽略 target / node_modules / .idea / __pycache__ / .trae
```

---

## 🚀 快速启动（Windows）

### 前置环境

| 工具 | 推荐版本 | 备注 |
|------|----------|------|
| JDK | 21.x | 跑新版后端（旧版 Tomcat 8.5 需 JDK 8，见"旧版部署"）|
| Maven | 3.9.x | 阿里云镜像（国内装依赖更快） |
| Node.js | **20.x 或更高**（本项目实际用 24.18.1） | **⚠️ Vite 8 需要 Node 20+**，Node 16 会报 `styleText` 语法错误。检查：`node -v` ≥ 20 |
| MySQL | 8.0.x | 端口 3306，root/123456，**数据库名 `project`**（SQL 脚本联系开发者导入）|
| Python | 3.11+ | 跑 pytest 自动化测试用（可选） |

### 三步骤启动新版

#### ① 启动后端（8081 端口）

```powershell
cd backend
mvn -o spring-boot:run
# 看到 "Tomcat started on port 8081" 即成功
# 验证：浏览器打开 http://localhost:8081/api/home 应返回 {"success":true,...} JSON
```

> `-o` 离线模式（之前已下好依赖时更快）。首次构建去掉 `-o` 让 Maven 下依赖。

#### ② 启动前端（5173 端口）

⚠️ **重要：确保 Node 版本 ≥ 20**
```powershell
# 先确认 Node 版本
node -v    # 如果显示 v16.x，需要切换到 Node 20+ 的路径

# 本项目作者机上 Node 24.18.1 在 D:\Vue.js\node.exe，所以先加 PATH：
$env:PATH = "D:\Vue.js;" + $env:PATH
node -v    # 应该显示 v24.x

cd frontend
npm install       # 首次 clone 需要装依赖（已有 node_modules 可跳过）
npm run dev
# 看到 "VITE v8.x  ready →  http://localhost:5173/" 即成功
```

#### ③ 打开体验

浏览器访问 👉 **http://localhost:5173/**

推荐体验完整流程：
`注册` → `登录` → `预约厨房`（选厨房+厨位+点几个空闲时段+填人数联系方式）→ `提交` → `个人中心`（付款 / 取消 / 评价）

---

## 🗄️ 数据库

- 数据库：`project`（MySQL 8，UTF-8）
- 表清单（9 张）：

| 表名 | 对应实体 | 作用 |
|------|----------|------|
| `user` | `User` | 用户账号（name/password/email） |
| `place` | `Place` | 厨房场所（名称、位置、介绍） |
| `placestadium` | `PlaceStadium` | 厨房下的厨位（名称、单价 fare、数量 num）|
| `stadiumplan` | `StadiumPlan` | 某厨位某一天的计划（psid+date+inode） |
| `stadiumplanitem` | `StadiumPlanItem` | 具体时段（beg/end 小时段，status=空闲/未付款/审核中/…）⚠️列`end`是MySQL保留字，加反引号 |
| `reserve` | `Reserve` | 预约订单（时间/金额/状态/人数/联系方式） |
| `reserve_item` | `ReserveItem` | 订单项（订单 id × 时段 item id，多对多） |
| `review` | `Review` | 评价（rid+pid+uid，score 1-5，content） |
| `news` | `News` | 新闻公告 |

### 关键状态流转

```
时段 StadiumPlanItem.status：
    空闲 ──▶ 用户提交预约 ──▶ 未付款 ──▶ 付款 ──▶ 审核中 ──▶ 管理员审核 ──▶ 审核通过（可评价）
      │                                 │                    │
      └── 用户取消释放 ◀─────────────────┘                    └──▶ 占用 / 维护

订单 Reserve.status 同步：
    未付款 ──▶ 审核中 ──▶ 审核通过 / 已拒绝
       └──▶ 已删除（软删除，保留历史记录）
```

---

## ✅ 自动化测试（44 条 pytest）

确保后端 8081 在运行，然后：

```powershell
cd tests
pip install requests pytest pytest-html    # 首次运行装依赖
python -m pytest -v                        # 全量跑，查看每条用例
python -m pytest --html=test_report.html   # 生成 HTML 测试报告
```

**测试覆盖范围**（10 个文件 44 条）：

| 测试文件 | 用例数 | 覆盖场景 |
|----------|--------|----------|
| `test_register.py` | 7 | 中英文注册、不自动登录、重名、中文名不冲突 |
| `test_login.py` | 8 | 成功/失败/空值/中文用户/会话持久/模拟 AJAX |
| `test_book.py` | 9 | ⭐预约核心：成功/重复时段/无时段/未登录/金额篡改/缺人数/缺联系方式/人数非法 |
| `test_cancel.py` | 4 | 取消释放时段/非归属订单/状态不可取消/不存在不 500 |
| `test_review.py` | 5 | 审核通过后评价/状态不对/其他用户/无评分/重复评价 |
| `test_view_reserve.py` | 4 | 查自己订单/未登录被拒/已取消仍在历史/跨用户不可见 |
| `test_session.py` | 3 | 登出清 session / 会话隔离 / 未登录查询 |
| `test_edge_cases.py` | 4 | 空参数不 500 / SQL 注入安全（name 字段） |

**保证**：后端 `@Transactional` 保证订单+订单项+时段状态**原子性**，测试连续跑 N 次都不会产生"脏数据"。

---

## 🔌 API 接口总览

> 统一前缀 `/api`，统一返回 `Result<T>`：
> ```json
> { "success": true,  "code": 200, "msg": "操作成功", "data": {...} }
> { "success": false, "code": 400, "msg": "错误原因", "data": null }
> ```

| 分类 | 方法 | 路径 | 入参（JSON 或 Query） | 鉴权 |
|------|------|------|------------------------|------|
| 首页 | GET | `/api/home` | — | 否 |
| 厨房 | GET | `/api/places` | `pid?` 单厨房详情，不传返回全部 | 否 |
| 预约数据 | GET | `/api/book` | `pid?`, `psid?` | 否 |
| **提交预约** | POST | `/api/book/submit` | `{pid, psid, fare, itemIds[], personCount, contact}` | ✅ 登录 |
| 注册 | POST | `/api/user/register` | `{name, password, email}` | 否 |
| 登录 | POST | `/api/user/login` | `{name, password}` → 写 session cookie | 否 |
| 登出 | POST | `/api/user/logout` | — | ✅ 登录 |
| 检查登录态 | GET | `/api/user/check-login` | 通过 session cookie 返回当前用户 | — |
| 改邮箱 | POST | `/api/user/edit` | `{email}` | ✅ 登录 |
| 我的订单 | GET | `/api/reserve/list` | — | ✅ 登录 |
| 付款 | POST | `/api/reserve/pay` | `{rid}` 自己的未付款订单 | ✅ 登录 |
| 取消 | POST | `/api/reserve/cancel` | `{rid}` 自己的未付款订单 | ✅ 登录 |
| 提交评价 | POST | `/api/review/add` | `{rid, score 1-5, content}` → 仅限审核通过订单 | ✅ 登录 |
| 厨房评价 | GET | `/api/review/list` | `pid=` 查询某厨房的全部评价+平均分 | 否 |

---

## 🐛 常见问题 & 踩坑记录

### 1. npm run dev 报 `SyntaxError: 'node:util' does not provide 'styleText'`
**原因**：Vite 8 依赖的 `rolldown` 需要 Node 20+ 的 `node:util.styleText` API，你当前的 Node 版本太低（16/18）。
**解决**：切换到 Node 20+。作者环境 Node 24 路径 `D:\Vue.js\node.exe`，临时加 PATH：`$env:PATH = "D:\Vue.js;" + $env:PATH`

### 2. 访问预约页时段列表全空，预约永远提示"没有有效的预约时段"
**原因**（踩过的大坑）：老系统有个隐形逻辑——访问预约页时若"今天/明天/后天的时段表还没建过"，要**自动补建** plan + 13 时段 item。最初 Spring Boot 迁移时把这段逻辑丢了，导致时段永远空。
**已修复**：`BookService.ensurePlansAndItems(psid, dates)` 每次打开预约页都会检查补建，缺哪个日期/哪个时段就补哪个。

### 3. 新建时段 item 时 MySQL 报语法错误（`end` 附近）
**原因**：`stadiumplanitem.end` 的列名 `end` 是 MySQL **保留字**（CASE...END），MyBatis-Plus `BaseMapper.insert` 默认不加反引号。
**已修复**：实体 `StadiumPlanItem.end` 加 `@TableField("`end`")` 强制加反引号。

### 4. 登录后刷新页面导航栏又变回"未登录"
**原因**：只把用户存在 Pinia 内存里，刷新就丢。
**已修复**：Vue Router 全局守卫 `beforeEach` 在**每次跳转前**调 `userStore.fetchLoginStatus()` → 请求 `/api/user/check-login` → 后端从 session cookie 恢复用户 → Pinia 重新赋值。这样刷新页面登录态也不会丢。

### 5. Vue 5173 调 8081 报跨域（CORS error）
**原因**：两端端口不同默认被浏览器拦；且登录用 cookie session，必须 `allowCredentials=true` 配合前端 `withCredentials=true`。
**已修复**：后端 `CorsConfig.addCorsMappings` 对 `/api/**` 配 `allowCredentials=true` + 前端 `axios.create({withCredentials:true})` + `vite.config.js` 把 `/api` 代理到 `http://localhost:8081`，三层保障。

---

## 📝 旧版 Servlet/JSP 部署（仅作参照）

新版不满足时才考虑。需要 JDK 8 + Tomcat 8.5。详见 `tomcat-instance/` 目录。由于沙箱无法写入 D 盘 Tomcat，旧版用项目内独立 CATALINA_BASE 部署：

```powershell
# 1. 用 JDK8 编译（C:\Program Files (x86)\Java\jdk1.8.0_202）
# 2. 设 CATALINA_BASE 为项目内 tomcat-instance，CATALINA_HOME 指向 D 盘 Tomcat 8.5
# 3. catalina.bat start → 访问 http://localhost:8080/willendless/
```

---

## 📜 License

项目代码保留所有权利，仅用于学习/演示/毕业设计参考。
