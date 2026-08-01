"""
注册功能自动化测试。

被测接口：POST {BASE_URL}/foreregister
表单字段：name, password, email

返回约定（需求变更后）：
- 注册成功 -> forward 回 login.jsp（HTTP 200），页面含"注册成功，请登录"。
  注意：注册仅完成账号创建，不再自动登录（不写 session）。
- 用户名已存在 -> forward 回 register.jsp（HTTP 200），页面含"用户名已经被使用"。
"""
import pytest
from conftest import BASE_URL, TEST_EMAIL_PREFIX, unique_name, unique_chinese_name, db_query


REGISTER_URL = f"{BASE_URL}/foreregister"


def post_register(session, name, password, email):
    """
    发起一次注册请求，allow_redirects=False 以便看清响应。
    返回 requests.Response。
    """
    return session.post(REGISTER_URL,
                        data={"name": name, "password": password, "email": email},
                        allow_redirects=False)


# ---------- 正常路径 ----------

def test_register_english_success(fresh_session, cleanup_users):
    """用唯一英文名注册，应成功（200 回到登录页，提示注册成功）。"""
    name = unique_name("autouser")
    email = TEST_EMAIL_PREFIX + "en_" + name + "@test.com"
    resp = post_register(fresh_session, name, "pass1234", email)

    # 注册成功后 forward 到 login.jsp，状态码 200（不是 302）
    assert resp.status_code == 200, f"期望 200，实际 {resp.status_code}"
    assert "注册成功" in resp.text or "登录" in resp.text, \
        "页面应提示注册成功并显示登录表单"

    # 落库校验：用户真的写进 DB 了，且名字正确（非乱码）
    rows = db_query(f"SELECT name FROM user WHERE email='{email}';")
    assert name in rows, f"DB 中应能查到正确用户名 {name}，实际: {rows}"


def test_register_not_auto_login(fresh_session, cleanup_users):
    """
    【核心用例】注册成功后不应自动登录。
    checkLogin 应返回 fail，说明 session 里没有 user。
    """
    name = unique_name("autologin")
    email = TEST_EMAIL_PREFIX + "al_" + name + "@test.com"
    post_register(fresh_session, name, "pass1234", email)

    # 注册后不应处于登录态，checkLogin 必须返回 fail
    r = fresh_session.get(f"{BASE_URL}/forecheckLogin", allow_redirects=False)
    assert r.text.strip() == "fail", \
        f"注册后不应自动登录，checkLogin 应返回 fail，实际: {r.text}"


def test_register_then_manual_login(fresh_session, cleanup_users):
    """
    【核心用例】注册后用手动登录能成功。
    验证"注册只注册，登录要手动"的完整流程：注册 → 手动登录 → checkLogin=success。
    """
    name = unique_name("manual")
    email = TEST_EMAIL_PREFIX + "ml_" + name + "@test.com"
    post_register(fresh_session, name, "pass1234", email)

    # 注册后未登录
    r1 = fresh_session.get(f"{BASE_URL}/forecheckLogin", allow_redirects=False)
    assert r1.text.strip() == "fail"

    # 手动调 forelogin 登录
    r2 = fresh_session.post(f"{BASE_URL}/forelogin",
                            data={"name": name, "password": "pass1234"},
                            allow_redirects=False)
    assert r2.status_code == 302, f"手动登录应 302 跳 forehome，实际 {r2.status_code}"
    assert "forehome" in r2.headers.get("Location", "")

    # 登录后 checkLogin 应返回 success
    r3 = fresh_session.get(f"{BASE_URL}/forecheckLogin", allow_redirects=False)
    assert r3.text.strip() == "success", \
        f"手动登录后应处于登录态，实际: {r3.text}"


# ---------- 异常路径 ----------

def test_register_duplicate_name(fresh_session, cleanup_users):
    """重复用户名应被拒绝，回到注册页并提示。"""
    name = unique_name("dup")
    email1 = TEST_EMAIL_PREFIX + "d1_" + name + "@test.com"
    email2 = TEST_EMAIL_PREFIX + "d2_" + name + "@test.com"

    # 第一次注册成功（200 回登录页）
    r1 = post_register(fresh_session, name, "pass1234", email1)
    assert r1.status_code == 200

    # 第二次同名应失败（forward register.jsp，200，含提示）
    r2 = post_register(fresh_session, name, "pass1234", email2)
    assert r2.status_code == 200, f"重复用户名应回 200 注册页，实际 {r2.status_code}"
    assert "用户名已经被使用" in r2.text or "已经被使用" in r2.text, \
        "应提示用户名已被使用"


# ---------- 中文用户名（重点：暴露转码 bug） ----------

def test_register_chinese_name_stored_correctly(fresh_session, cleanup_users):
    """
    【重点用例】中文名字注册后，DB 里存的名字应当是原样中文，不能变成 "????"。

    设计动机：
    EncodingFilter 已经设置了 UTF-8，getParameter 拿到的就是正确中文。
    但 ForeServlet.register 里又做了一次 new String(name.getBytes("ISO-8859-1"),"UTF-8")，
    ISO-8859-1 无法编码中文，每个中文字符被替换成 '?'，导致落库变成 "????"。
    本用例直击该 bug。
    """
    name = unique_chinese_name()
    email = TEST_EMAIL_PREFIX + "cn_" + uuid_hex() + "@test.com"
    resp = post_register(fresh_session, name, "pass1234", email)

    # 不管跳转如何，先看 DB 里到底存了什么
    rows = db_query(f"SELECT name FROM user WHERE email='{email}';")
    assert name in rows, \
        f"中文用户名应原样落库。期望含 [{name}]，实际 DB 内容: [{rows.strip()}]"


def test_register_two_different_chinese_names_not_collide(fresh_session, cleanup_users):
    """
    【重点用例】两个不同的中文名字注册，不应被判为重名。

    设计动机：
    若转码 bug 存在，"张三" 和 "李四" 落库都会变成 "????"，
    那么第二个用户注册时 isExist("????") 为 true，会被误判为重名。
    这条用例把"中文转码 bug"放大成"功能不可用"级别的故障。
    """
    name1 = unique_chinese_name()
    name2 = unique_chinese_name()
    email1 = TEST_EMAIL_PREFIX + "c2a_" + uuid_hex() + "@test.com"
    email2 = TEST_EMAIL_PREFIX + "c2b_" + uuid_hex() + "@test.com"

    r1 = post_register(fresh_session, name1, "pass1234", email1)
    r2 = post_register(fresh_session, name2, "pass1234", email2)

    # 两个不同名字都应注册成功（200 回登录页）
    assert r1.status_code == 200, f"第一个中文名注册应成功，实际 {r1.status_code}"
    assert r2.status_code == 200, \
        f"第二个不同中文名不应被判重，应 200 成功，实际 {r2.status_code}；" \
        f"响应片段: {r2.text[:200]}"


def uuid_hex():
    import uuid
    return uuid.uuid4().hex[:8]
