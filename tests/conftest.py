"""
pytest 公共配置文件（Spring Boot 版）。

变化（对比旧版）：
- BASE_URL 从 8080/willendless 改成 8081（Spring Boot 内嵌 Tomcat）
- 所有请求改为 JSON 格式（Content-Type: application/json）
- 断言改为检查 r.json()["success"]
"""
import os
import uuid
import pytest
import requests
import subprocess

# Spring Boot 后端地址（8081 端口，无上下文路径）
BASE_URL = "http://localhost:8081"

# MySQL 直连配置（不变，和旧系统共用同一个数据库）
MYSQL_EXE = r"D:\mysql8\bin\mysql.exe"
DB_USER = "root"
DB_PWD = "123456"
DB_NAME = "project"

# 测试用户统一使用这个邮箱前缀，方便测试结束后一键清理
TEST_EMAIL_PREFIX = "auto_test_"


def db_query(sql):
    """执行 SQL 查询，返回结果文本。"""
    cmd = [MYSQL_EXE, f"-u{DB_USER}", f"-p{DB_PWD}", "-D", DB_NAME,
           "--default-character-set=utf8", "-e", sql]
    res = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8")
    return res.stdout


def db_execute(sql):
    """执行写操作 SQL。"""
    db_query(sql)


def db_first_row(sql):
    """执行 SQL，返回第一行（dict）。"""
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
    """执行 SQL，返回所有行（list of dict）。"""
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
    """第二个独立的 HTTP 会话。"""
    s = requests.Session()
    yield s
    s.close()


@pytest.fixture
def cleanup_users():
    """测试结束后清理测试数据。"""
    created_names = []
    yield created_names

    users = db_all_rows(
        f"SELECT id FROM user WHERE email LIKE '{TEST_EMAIL_PREFIX}%';"
    )
    user_ids = [str(u["id"]) for u in users if u.get("id")]
    if user_ids:
        in_users = ",".join(user_ids)
        db_execute(
            "UPDATE stadiumplanitem SET status='空闲' WHERE id IN ("
            "  SELECT ri.piid FROM reserveitem ri "
            "  JOIN reserve r ON r.id = ri.rid "
            f" WHERE r.uid IN ({in_users}));"
        )
        db_execute(f"DELETE FROM review WHERE uid IN ({in_users});")
        db_execute(
            f"DELETE FROM reserveitem WHERE rid IN "
            f"(SELECT id FROM reserve WHERE uid IN ({in_users}));"
        )
        db_execute(f"DELETE FROM reserve WHERE uid IN ({in_users});")
    db_execute(f"DELETE FROM user WHERE email LIKE '{TEST_EMAIL_PREFIX}%';")
    db_execute(
        "UPDATE stadiumplanitem SET status='空闲' "
        "WHERE status='未付款' AND id NOT IN "
        "(SELECT piid FROM reserveitem WHERE piid IS NOT NULL);"
    )
    # 清理注册测试创建的非前缀用户
    db_execute("DELETE FROM user WHERE name LIKE 'sbtest%';")


def unique_name(prefix="auto"):
    return f"{prefix}_{uuid.uuid4().hex[:8]}"


def unique_chinese_name():
    return f"测试用户{uuid.uuid4().hex[:6]}"


# ========== 共用辅助函数 ==========

def register_and_login(session, name=None, password="pass1234"):
    """
    注册新用户并登录。
    返回 (name, email, password)。
    """
    if name is None:
        name = unique_name("scene")
    email = TEST_EMAIL_PREFIX + "reglogin_" + uuid.uuid4().hex[:8] + "@test.com"
    # 注册（JSON POST）
    session.post(f"{BASE_URL}/api/user/register",
                 json={"name": name, "password": password, "email": email},
                 timeout=10)
    # 登录（JSON POST）
    session.post(f"{BASE_URL}/api/user/login",
                 json={"name": name, "password": password},
                 timeout=10)
    return name, email, password


def find_available_psid_and_slot():
    """
    去数据库找一个可以预约的 psid + 今天空闲的时段 item id。
    返回 (pid, psid, item_id, unit_fare)。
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

    # 触发动态建表（访问 /api/book 会触发时段生成）
    ps_rows = db_all_rows("SELECT id FROM placestadium ORDER BY id;")
    for ps in ps_rows:
        try:
            psid = int(ps["id"])
        except Exception:
            continue
        requests.get(f"{BASE_URL}/api/book", params={"psid": psid},
                     timeout=15)
        hit = _raw()
        if hit is not None:
            return hit

    requests.get(f"{BASE_URL}/api/book", timeout=15)
    hit = _raw()
    if hit is not None:
        return hit

    raise RuntimeError("数据库里找不到任何空闲的预约时段")


def book_one_slot(session):
    """
    创建一笔预约订单。
    返回 {pid, psid, item_id, unit_fare, response}。
    """
    pid, psid, item_id, unit_fare = find_available_psid_and_slot()
    # Spring Boot 版：JSON POST，itemIds 是数组
    payload = {
        "pid": pid, "psid": psid, "fare": unit_fare,
        "itemIds": [item_id],
        "personCount": 3, "contact": "13800138000"
    }
    resp = session.post(f"{BASE_URL}/api/book/submit", json=payload, timeout=10)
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
    return db_first_row(f"SELECT * FROM reserve WHERE id={rid};")


def update_reserve_status(rid, status):
    db_execute(f"UPDATE reserve SET status='{status}' WHERE id={rid};")


def get_pid_for_reserve(rid):
    """从订单 id 反查 place id。"""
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
