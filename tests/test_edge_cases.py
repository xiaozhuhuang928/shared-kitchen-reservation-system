"""
边界与安全探索性测试：主动挖 bug。
这些用例故意构造异常输入，看后端是否健壮。
预期：部分用例会失败（即暴露 bug），失败的就是要修的。
"""
import uuid
import requests
from conftest import BASE_URL, TEST_EMAIL_PREFIX, unique_name, db_execute, db_query


REGISTER_URL = f"{BASE_URL}/foreregister"
LOGIN_URL = f"{BASE_URL}/forelogin"
AJAX_URL = f"{BASE_URL}/foreloginAjax"


# ---------- 缺字段：后端不应抛 500 ----------

def test_register_without_name_should_not_500(fresh_session, cleanup_users):
    """注册时不传 name 参数，后端应优雅处理，不能抛 NPE 导致 500。"""
    email = TEST_EMAIL_PREFIX + "noname_" + uuid.uuid4().hex[:6] + "@test.com"
    r = fresh_session.post(REGISTER_URL,
                           data={"password": "p1", "email": email},
                           allow_redirects=False)
    assert r.status_code != 500, \
        f"缺 name 不应导致 500（NPE），实际 {r.status_code}"


def test_register_without_password_should_not_500(fresh_session, cleanup_users):
    """注册时不传 password，不应 500。"""
    name = unique_name("nopwd")
    email = TEST_EMAIL_PREFIX + "nopwd_" + name + "@test.com"
    r = fresh_session.post(REGISTER_URL,
                           data={"name": name, "email": email},
                           allow_redirects=False)
    assert r.status_code != 500, f"缺 password 不应 500，实际 {r.status_code}"


def test_login_without_password_should_not_500(fresh_session):
    """登录不传 password，不应 500。"""
    r = fresh_session.post(LOGIN_URL, data={"name": "someuser"}, allow_redirects=False)
    assert r.status_code != 500, f"缺 password 不应 500，实际 {r.status_code}"


# ---------- login 与 loginAjax 行为一致性 ----------

def test_login_vs_loginajax_html_name_consistency(fresh_session, cleanup_users):
    """
    【挖掘用例】同一个含 HTML 特殊字符的用户名，
    /forelogin 和 /foreloginAjax 登录结果应当一致。

    设计动机：
    - ForeServlet.login 对 name 做了 HtmlUtils.htmlEscape
    - ForeServlet.loginAjax 没做 htmlEscape
    - 但注册时 name 是 escape 后存库的
    - 于是 login 能查到，loginAjax 查不到 → 两个接口行为不一致
    """
    raw_name = "u<b>" + uuid.uuid4().hex[:4]   # 含 HTML 特殊字符
    email = TEST_EMAIL_PREFIX + "html_" + uuid.uuid4().hex[:6] + "@test.com"
    pwd = "pass1234"

    # 先注册（register 内部会 htmlEscape 后存库）
    fresh_session.post(REGISTER_URL,
                       data={"name": raw_name, "password": pwd, "email": email},
                       allow_redirects=False)

    # 用新 session 分别测两个登录接口
    s1 = requests.Session()
    s2 = requests.Session()
    try:
        r_login = s1.post(LOGIN_URL, data={"name": raw_name, "password": pwd},
                          allow_redirects=False)
        r_ajax = s2.post(AJAX_URL, data={"name": raw_name, "password": pwd},
                         allow_redirects=False)

        login_ok = r_login.status_code == 302 and "forehome" in r_login.headers.get("Location", "")
        ajax_ok = r_ajax.text.strip() == "success"

        # 两个接口对同一凭据应当一致（要么都成功，要么都失败）
        assert login_ok == ajax_ok, \
            f"login 和 loginAjax 行为不一致: login={login_ok}(status={r_login.status_code}) " \
            f"loginAjax={ajax_ok}(body={r_ajax.text!r})"
    finally:
        s1.close()
        s2.close()


# ---------- SQL 注入韧性 ----------

def test_login_sql_injection_name(fresh_session):
    """用户名含经典 SQL 注入串，应查不到、登录失败，不能出错或绕过。"""
    payload = "x' OR '1'='1"
    r = fresh_session.post(LOGIN_URL, data={"name": payload, "password": "anything"},
                           allow_redirects=False)
    # 必须是登录失败（200 提示错误），不能 302 成功，不能 500
    assert r.status_code == 200, f"注入用例应回到登录页 200，实际 {r.status_code}"
    assert "账号密码错误" in r.text


def test_register_sql_injection_name_safe(fresh_session, cleanup_users):
    """注册名含 SQL 注入串，应被当作普通字符串安全存入，不报错不绕过。"""
    payload = "a'; DROP TABLE user;--"
    email = TEST_EMAIL_PREFIX + "sqli_" + uuid.uuid4().hex[:6] + "@test.com"
    r = fresh_session.post(REGISTER_URL,
                           data={"name": payload, "password": "p1", "email": email},
                           allow_redirects=False)
    # 不应 500；表必须还在
    assert r.status_code != 500, f"注册注入用例不应 500，实际 {r.status_code}"
    # user 表必须仍然存在（没被 DROP）
    tables = db_query("SHOW TABLES LIKE 'user';")
    assert "user" in tables, "user 表不应被删除"
