"""
Session 管理测试（Spring Boot 版）。
"""
import pytest
from conftest import BASE_URL, register_and_login


def test_check_login_before_login(fresh_session):
    """未登录时检查登录态返回失败。"""
    r = fresh_session.get(f"{BASE_URL}/api/user/check-login", timeout=10)
    assert r.json()["success"] is False


def test_logout_clears_session(fresh_session):
    """登出后 session 清除。"""
    register_and_login(fresh_session)
    r1 = fresh_session.get(f"{BASE_URL}/api/user/check-login", timeout=10)
    assert r1.json()["success"] is True
    fresh_session.post(f"{BASE_URL}/api/user/logout", timeout=10)
    r2 = fresh_session.get(f"{BASE_URL}/api/user/check-login", timeout=10)
    assert r2.json()["success"] is False


def test_session_isolated_between_sessions(fresh_session, fresh_session2):
    """两个 session 互不干扰。"""
    register_and_login(fresh_session)
    # session2 没登录
    r = fresh_session2.get(f"{BASE_URL}/api/user/check-login", timeout=10)
    assert r.json()["success"] is False
    # session1 仍登录
    r = fresh_session.get(f"{BASE_URL}/api/user/check-login", timeout=10)
    assert r.json()["success"] is True
