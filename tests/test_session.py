"""
会话相关功能测试：checkLogin、logout、未登录访问受保护页面。

被测接口：
- GET  {BASE_URL}/forecheckLogin   返回 success / fail
- GET  {BASE_URL}/forelogout       登出，302 跳 forehome
"""
from conftest import BASE_URL, TEST_EMAIL_PREFIX, unique_name, db_execute, db_query


def test_check_login_before_login(fresh_session):
    """未登录时 checkLogin 应返回 fail。"""
    r = fresh_session.get(f"{BASE_URL}/forecheckLogin", allow_redirects=False)
    assert r.text.strip() == "fail", f"未登录应返回 fail，实际: {r.text}"


def test_logout_clears_session(fresh_session, cleanup_users):
    """登录后再登出，session 应被清空。"""
    name = unique_name("logout")
    email = TEST_EMAIL_PREFIX + "lo_" + name + "@test.com"
    db_execute(f"INSERT INTO user VALUES(null, '{name}', 'pass1234', '{email}');")

    fresh_session.post(f"{BASE_URL}/forelogin",
                       data={"name": name, "password": "pass1234"},
                       allow_redirects=False)
    # 登出
    r = fresh_session.get(f"{BASE_URL}/forelogout", allow_redirects=False)
    assert r.status_code == 302, f"登出应 302，实际 {r.status_code}"
    assert "forehome" in r.headers.get("Location", "")

    # 登出后 checkLogin 应再次 fail
    r2 = fresh_session.get(f"{BASE_URL}/forecheckLogin", allow_redirects=False)
    assert r2.text.strip() == "fail", f"登出后应 fail，实际: {r2.text}"


def test_session_isolated_between_sessions(cleanup_users):
    """两个不同 session 的登录态应相互隔离。"""
    import requests
    name = unique_name("iso")
    email = TEST_EMAIL_PREFIX + "iso_" + name + "@test.com"
    db_execute(f"INSERT INTO user VALUES(null, '{name}', 'pass1234', '{email}');")

    s1 = requests.Session()
    s2 = requests.Session()
    try:
        # s1 登录，s2 不登录
        s1.post(f"{BASE_URL}/forelogin",
                data={"name": name, "password": "pass1234"},
                allow_redirects=False)
        r1 = s1.get(f"{BASE_URL}/forecheckLogin", allow_redirects=False)
        r2 = s2.get(f"{BASE_URL}/forecheckLogin", allow_redirects=False)
        assert r1.text.strip() == "success"
        assert r2.text.strip() == "fail", "未登录的 session 不应拿到 success"
    finally:
        s1.close()
        s2.close()
