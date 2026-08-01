"""
登录功能自动化测试。

被测接口：POST {BASE_URL}/forelogin
表单字段：name, password

返回约定：
- 普通用户登录成功 -> 302 跳 forehome，session 写入 user
- root 登录成功 -> 302 跳 admin_place_list（后台）
- 登录失败 -> 200，forward 回 login.jsp，含 "账号密码错误"
"""
import uuid
import pytest
from conftest import BASE_URL, TEST_EMAIL_PREFIX, unique_name, db_query, db_execute


LOGIN_URL = f"{BASE_URL}/forelogin"


def post_login(session, name, password):
    """发起登录请求，不自动跟随重定向，方便判断 302。"""
    return session.post(LOGIN_URL,
                        data={"name": name, "password": password},
                        allow_redirects=False)


def _insert_user_via_sql(name, password, email):
    """直接用 SQL 塞一条用户，绕开 Servlet，保证 DB 里中文是正确的。"""
    db_execute(
        f"INSERT INTO user VALUES(null, '{name}', '{password}', '{email}');"
    )


# ---------- 正常路径 ----------

def test_login_success(fresh_session, cleanup_users):
    """正确账号密码登录普通用户，应 302 跳 forehome。"""
    name = unique_name("loginok")
    email = TEST_EMAIL_PREFIX + "ok_" + name + "@test.com"
    _insert_user_via_sql(name, "pass1234", email)

    resp = post_login(fresh_session, name, "pass1234")
    assert resp.status_code == 302, f"期望 302，实际 {resp.status_code}"
    assert "forehome" in resp.headers.get("Location", "")


def test_login_root_redirects_admin(fresh_session):
    """root 账号登录应跳到后台 admin_place_list。DB 中 root 密码为 root。"""
    resp = post_login(fresh_session, "root", "root")
    assert resp.status_code == 302, f"期望 302，实际 {resp.status_code}"
    assert "admin_place_list" in resp.headers.get("Location", ""), \
        f"root 应跳后台，实际 Location: {resp.headers.get('Location')}"


def test_login_session_persist(fresh_session, cleanup_users):
    """登录后 checkLogin 应返回 success，证明 session 已写入。"""
    name = unique_name("sess")
    email = TEST_EMAIL_PREFIX + "s_" + name + "@test.com"
    _insert_user_via_sql(name, "pass1234", email)

    post_login(fresh_session, name, "pass1234")
    r = fresh_session.get(f"{BASE_URL}/forecheckLogin", allow_redirects=False)
    assert r.text.strip() == "success", f"登录态校验失败: {r.text}"


# ---------- 异常路径 ----------

def test_login_wrong_password(fresh_session, cleanup_users):
    """密码错误应回到登录页并提示。"""
    name = unique_name("wrongpwd")
    email = TEST_EMAIL_PREFIX + "wp_" + name + "@test.com"
    _insert_user_via_sql(name, "pass1234", email)

    resp = post_login(fresh_session, name, "wrong_password")
    assert resp.status_code == 200, f"失败应 forward 回 200，实际 {resp.status_code}"
    assert "账号密码错误" in resp.text, "应提示账号密码错误"


def test_login_nonexistent_user(fresh_session):
    """不存在的用户登录应失败。"""
    resp = post_login(fresh_session, "no_such_user_xyz", "whatever")
    assert resp.status_code == 200
    assert "账号密码错误" in resp.text


def test_login_empty_name(fresh_session):
    """空用户名应失败而非抛 500。"""
    resp = post_login(fresh_session, "", "whatever")
    # 不应 500；要么 200 提示错误，要么 302（取决于实现），关键是不能崩
    assert resp.status_code != 500, "空用户名不应导致 500 错误"


# ---------- 中文用户名登录（重点：暴露转码 bug） ----------

def test_login_chinese_existing_user(fresh_session, cleanup_users):
    """
    【重点用例】用 DB 里已存在的中文用户名登录，应当成功。

    设计动机：
    - 先用 SQL 直接插入中文名用户（保证 DB 里中文正确）
    - 再通过 Web /forelogin 用该中文名登录
    - 期望 302 跳 forehome
    - 但若 ForeServlet.login 里多余的 ISO-8859-1 转码 bug 存在，
      "中文名" 会被转成 "????"，DB 查不到，登录失败回到 login.jsp
    """
    cn_name = f"测试登录{uuid.uuid4().hex[:6]}"
    email = TEST_EMAIL_PREFIX + "cnlogin_" + uuid.uuid4().hex[:6] + "@test.com"
    _insert_user_via_sql(cn_name, "cn123456", email)

    resp = post_login(fresh_session, cn_name, "cn123456")
    assert resp.status_code == 302, \
        f"中文用户名登录应成功 302，实际 {resp.status_code}；" \
        f"响应片段: {resp.text[:200]}"
    assert "forehome" in resp.headers.get("Location", ""), \
        f"应跳 forehome，实际 Location: {resp.headers.get('Location')}"


# ---------- loginAjax 接口 ----------

def test_login_ajax_success(fresh_session, cleanup_users):
    """foreloginAjax 正确凭据应返回 success 字符串。"""
    name = unique_name("ajax")
    email = TEST_EMAIL_PREFIX + "ax_" + name + "@test.com"
    _insert_user_via_sql(name, "pass1234", email)

    r = fresh_session.post(f"{BASE_URL}/foreloginAjax",
                           data={"name": name, "password": "pass1234"},
                           allow_redirects=False)
    assert r.text.strip() == "success", f"应返回 success，实际: {r.text}"


def test_login_ajax_wrong_password(fresh_session, cleanup_users):
    """foreloginAjax 错误凭据应返回 fail。"""
    name = unique_name("ajaxfail")
    email = TEST_EMAIL_PREFIX + "axf_" + name + "@test.com"
    _insert_user_via_sql(name, "pass1234", email)

    r = fresh_session.post(f"{BASE_URL}/foreloginAjax",
                           data={"name": name, "password": "bad"},
                           allow_redirects=False)
    assert r.text.strip() == "fail", f"应返回 fail，实际: {r.text}"
