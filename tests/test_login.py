"""
场景1：用户登录功能测试（Spring Boot 版）。
"""
import pytest
from conftest import BASE_URL, register_and_login, unique_name


def test_login_success(fresh_session):
    """正确用户名密码登录成功。"""
    name, _, password = register_and_login(fresh_session)
    # 退出后重新登录
    fresh_session.post(f"{BASE_URL}/api/user/logout", timeout=10)
    r = fresh_session.post(f"{BASE_URL}/api/user/login",
                           json={"name": name, "password": password},
                           timeout=10)
    data = r.json()
    assert data["success"] is True
    assert data["data"]["name"] == name


def test_login_session_persist(fresh_session):
    """登录后 session 持久保持。"""
    register_and_login(fresh_session)
    r1 = fresh_session.get(f"{BASE_URL}/api/user/check-login", timeout=10)
    r2 = fresh_session.get(f"{BASE_URL}/api/user/check-login", timeout=10)
    assert r1.json()["success"] is True
    assert r2.json()["success"] is True


def test_login_wrong_password(fresh_session):
    """错误密码登录失败。"""
    name, _, _ = register_and_login(fresh_session)
    fresh_session.post(f"{BASE_URL}/api/user/logout", timeout=10)
    r = fresh_session.post(f"{BASE_URL}/api/user/login",
                           json={"name": name, "password": "wrongpass"},
                           timeout=10)
    assert r.json()["success"] is False


def test_login_nonexistent_user(fresh_session):
    """不存在的用户登录失败。"""
    r = fresh_session.post(f"{BASE_URL}/api/user/login",
                           json={"name": "no_such_user_xyz", "password": "pass"},
                           timeout=10)
    assert r.json()["success"] is False


def test_login_empty_name(fresh_session):
    """空用户名登录失败，不 500。"""
    r = fresh_session.post(f"{BASE_URL}/api/user/login",
                           json={"name": "", "password": "pass"},
                           timeout=10)
    assert r.status_code == 200
    assert r.json()["success"] is False


def test_login_chinese_existing_user(fresh_session):
    """中文用户名登录成功。"""
    from conftest import unique_chinese_name
    name = unique_chinese_name()
    register_and_login(fresh_session, name=name)
    fresh_session.post(f"{BASE_URL}/api/user/logout", timeout=10)
    r = fresh_session.post(f"{BASE_URL}/api/user/login",
                           json={"name": name, "password": "pass1234"},
                           timeout=10)
    assert r.json()["success"] is True


def test_login_ajax_success(fresh_session):
    """AJAX 登录（现在就是普通的 JSON 登录）。"""
    name, _, password = register_and_login(fresh_session)
    fresh_session.post(f"{BASE_URL}/api/user/logout", timeout=10)
    r = fresh_session.post(f"{BASE_URL}/api/user/login",
                           json={"name": name, "password": password},
                           timeout=10)
    assert r.json()["success"] is True


def test_login_ajax_wrong_password(fresh_session):
    """AJAX 登录密码错误。"""
    name, _, _ = register_and_login(fresh_session)
    fresh_session.post(f"{BASE_URL}/api/user/logout", timeout=10)
    r = fresh_session.post(f"{BASE_URL}/api/user/login",
                           json={"name": name, "password": "wrong"},
                           timeout=10)
    assert r.json()["success"] is False
