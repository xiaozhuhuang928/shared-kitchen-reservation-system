"""
pytest 公共配置文件。

作用（小白讲解）：
- BASE_URL: 被测项目的根地址，所有测试都从这里发起请求。
- mysql_exe / DB_CONN: 用来直连 MySQL 查数据，验证接口背后的真实落库情况。
- cleanup_users: 每个测试跑完自动清理它创建的测试用户，不污染数据库。
- fresh_session: 每个测试用全新的 requests.Session，保证 cookie 互不影响。
"""
import os
import uuid
import pytest
import requests
import subprocess

# 被测项目地址（Tomcat 部署的上下文路径是 /willendless）
BASE_URL = "http://localhost:8080/willendless"

# MySQL 命令行路径（已确认本机位置），用于直连数据库做验证
MYSQL_EXE = r"D:\mysql8\bin\mysql.exe"
DB_USER = "root"
DB_PWD = "123456"
DB_NAME = "project"

# 测试用户统一使用这个邮箱前缀，方便测试结束后一键清理
TEST_EMAIL_PREFIX = "auto_test_"


def db_query(sql):
    """
    小工具：执行一条 SQL 查询，返回结果文本。
    用 subprocess 调 mysql.exe，不依赖 pymysql，零额外安装。
    """
    cmd = [MYSQL_EXE, f"-u{DB_USER}", f"-p{DB_PWD}", "-D", DB_NAME,
           "--default-character-set=utf8", "-e", sql]
    # shell=False，且把密码放在参数里；stderr 丢弃密码警告
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    return res.stdout


def db_execute(sql):
    """小工具：执行一条写操作 SQL（insert/update/delete）。"""
    db_query(sql)


def db_first_row(sql):
    """
    小工具：执行 SQL，返回第一行数据（dict 形式，列名→值）。
    没数据返回 None。这样测试里不用自己按 \t 切，稳多了。
    """
    out = db_query(sql).strip()
    if not out:
        return None
    lines = out.splitlines()
    if len(lines) < 2:
        return None
    headers = lines[0].split("\t")
    values = lines[1].split("\t")
    return dict(zip(headers, values))


def db_all_rows(sql):
    """小工具：执行 SQL，返回所有行（list of dict）。"""
    out = db_query(sql).strip()
    if not out:
        return []
    lines = out.splitlines()
    if len(lines) < 2:
        return []
    headers = lines[0].split("\t")
    result = []
    for line in lines[1:]:
        values = line.split("\t")
        result.append(dict(zip(headers, values)))
    return result


@pytest.fixture
def fresh_session():
    """每个测试用例拿到一个干净的会话（带独立 cookie）。"""
    s = requests.Session()
    yield s
    s.close()


@pytest.fixture
def fresh_session2():
    """
    第二个独立的 HTTP 会话（和 fresh_session 完全不同的 cookie 罐）。
    用于 A/B 两个不同用户对同一份数据做权限类测试。
    """
    s = requests.Session()
    yield s
    s.close()


@pytest.fixture
def cleanup_users():
    """
    记录测试中创建的用户名。测试结束后一起清理：
    - 删测试邮箱前缀的用户
    - 删他相关的 reserve / reserveitem / review
    - 把被占用的 stadiumplanitem 状态恢复成"空闲"（否则下次测试没时段可约）
    """
    created_names = []
    yield created_names

    # 1) 先找出所有即将被删的测试用户 id（用邮箱前缀定位）
    users = db_all_rows(
        f"SELECT id FROM user WHERE email LIKE '{TEST_EMAIL_PREFIX}%';"
    )
    user_ids = [str(u["id"]) for u in users if u.get("id")]
    if user_ids:
        in_users = ",".join(user_ids)
        # 2) 把这些用户关联的、已经占用的 stadiumplanitem 归还给"空闲"
        #    关联路径：stadiumplanitem.id = reserveitem.piid，reserveitem.rid = reserve.id，reserve.uid IN (...)
        db_execute(
            "UPDATE stadiumplanitem SET status='空闲' WHERE id IN ("
            "  SELECT ri.piid FROM reserveitem ri "
            "  JOIN reserve r ON r.id = ri.rid "
            f" WHERE r.uid IN ({in_users}));"
        )
        # 3) 清理 review / reserveitem / reserve（注意顺序：外键依赖）
        db_execute(
            f"DELETE FROM review WHERE uid IN ({in_users});"
        )
        db_execute(
            f"DELETE FROM reserveitem WHERE rid IN "
            f"(SELECT id FROM reserve WHERE uid IN ({in_users}));"
        )
        db_execute(f"DELETE FROM reserve WHERE uid IN ({in_users});")
    # 4) 最后再删用户
    db_execute(f"DELETE FROM user WHERE email LIKE '{TEST_EMAIL_PREFIX}%';")
    # 5) 兜底：把所有状态是"未付款"且时间超过 1 小时、归属用户不存在的（孤儿）时段也清回"空闲"
    db_execute(
        "UPDATE stadiumplanitem SET status='空闲' "
        "WHERE status='未付款' AND id NOT IN "
        "(SELECT piid FROM reserveitem WHERE piid IS NOT NULL);"
    )


def unique_name(prefix="auto"):
    """生成唯一用户名，避免和已有数据冲突。"""
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def unique_chinese_name():
    """生成唯一的中文名字，用来暴露中文转码 bug。"""
    # 用中文姓氏 + 随机串，确保不同测试用例互不冲突
    return f"测试用户{uuid.uuid4().hex[:6]}"


# ========== 下面是五大场景共用的辅助函数 ==========

def register_and_login(session, name=None, password="pass1234"):
    """
    小工具：注册一个新用户并登录到当前 session。
    返回 (name, email, password)，方便后续用。
    """
    if name is None:
        name = unique_name("scene")
    email = TEST_EMAIL_PREFIX + "reglogin_" + uuid.uuid4().hex[:8] + "@test.com"
    session.post(f"{BASE_URL}/foreregister",
                 data={"name": name, "password": password, "email": email},
                 allow_redirects=False)
    # 如果 register 内部没登录（比如重定向被关了），手动再登录一下
    session.post(f"{BASE_URL}/forelogin",
                 data={"name": name, "password": password},
                 allow_redirects=False)
    return name, email, password


def find_available_psid_and_slot():
    """
    小工具：去数据库里找一个可以预约的 psid(厨位 id) 以及今天空闲的时段 item id。
    返回 (pid, psid, item_id, unit_fare)
    设计理由：自动化测试不能依赖某个硬编码的时段永远空闲，所以动态查。
    """
    def _raw():
        sql = ("SELECT p.id AS pid, ps.id AS psid, ps.fare AS fare, spi.id AS spi_id "
               "FROM place p "
               "JOIN placestadium ps ON ps.pid = p.id "
               "JOIN stadiumplan sp ON sp.psid = ps.id AND sp.date = CURDATE() "
               "JOIN stadiumplanitem spi ON spi.spid = sp.id AND spi.status = '空闲' "
               "LIMIT 1")
        rows = db_query(sql).strip()
        if not rows:
            return None
        lines = rows.splitlines()
        if len(lines) < 2:
            return None
        parts = lines[1].split("\t")
        return int(parts[0]), int(parts[1]), int(parts[3]), int(parts[2])

    hit = _raw()
    if hit is not None:
        return hit

    # 今天的 stadiumplan 还没建（动态建表机制：StadiumPlanDAO.search 被访问才建）
    # 所以先访问 /forebook?psid=<N> 分别触发每个 psid 动态生成今天的安排 + 13 个时段
    ps_rows = db_all_rows("SELECT id FROM placestadium ORDER BY id;")
    for ps in ps_rows:
        try:
            psid = int(ps["id"])
        except Exception:
            continue
        requests.get(f"{BASE_URL}/forebook", params={"psid": psid},
                     allow_redirects=True, timeout=15)
        hit = _raw()
        if hit is not None:
            return hit

    # 兜底：再纯触发一下 /forebook 让默认 psid 也建出来
    requests.get(f"{BASE_URL}/forebook", allow_redirects=True, timeout=15)
    hit = _raw()
    if hit is not None:
        return hit

    raise RuntimeError("数据库里找不到任何空闲的预约时段，需要先手工加一些 placestadium + stadiumplanitem 测试数据")


def book_one_slot(session):
    """
    小工具：创建一笔预约订单（预约 1 个时段的厨位）。
    返回 {pid, psid, item_id, unit_fare, reserve_id_after_db}。
    不会验证成功与否，由测试自己判断。
    """
    pid, psid, item_id, unit_fare = find_available_psid_and_slot()
    data = {"pid": str(pid), "psid": str(psid), "fare": str(unit_fare),
            str(item_id): str(item_id)}
    resp = session.post(f"{BASE_URL}/forebookSubmit", data=data, allow_redirects=False)
    # 查刚创建的订单：当前用户最近的未付款订单
    return {
        "pid": pid, "psid": psid, "item_id": item_id, "unit_fare": unit_fare,
        "response": resp,
    }


def get_latest_reserve_id_for_user(name):
    """根据用户名查他最新的预约订单 id。"""
    row = db_first_row(
        "SELECT r.id FROM reserve r JOIN user u ON u.id = r.uid "
        f"WHERE u.name='{name}' ORDER BY r.id DESC LIMIT 1"
    )
    if row is None:
        return None
    return int(row["id"])


def get_reserve_by_id(rid):
    """根据订单 id 取订单（字典）。"""
    return db_first_row(f"SELECT * FROM reserve WHERE id={rid};")


def update_reserve_status(rid, status):
    """用 SQL 改订单状态，方便模拟"审核通过"、"已付款"等场景。"""
    db_execute(f"UPDATE reserve SET status='{status}' WHERE id={rid};")


def get_pid_for_reserve(rid):
    """
    从订单 id 反查所属的 place(id=pid，即厨房大类别id)。
    关联路径：reserve → reserveitem → stadiumplanitem → stadiumplan → placestadium → place
    这是测试里专用的 SQL 辅助函数，避免写一串 JOIN 出错。
    """
    row = db_first_row(
        "SELECT DISTINCT ps.pid AS pid "
        "FROM reserve r "
        "JOIN reserveitem ri ON ri.rid = r.id "
        "JOIN stadiumplanitem spi ON spi.id = ri.piid "
        "JOIN stadiumplan sp ON sp.id = spi.spid "
        "JOIN placestadium ps ON ps.id = sp.psid "
        f"WHERE r.id = {rid} LIMIT 1;"
    )
    if row is None or row.get("pid") in (None, ""):
        return None
    return int(row["pid"])
