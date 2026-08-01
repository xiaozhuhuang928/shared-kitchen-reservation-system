"""
边界和安全测试（Spring Boot 版）。
"""
import pytest
from conftest import BASE_URL, register_and_login


def test_register_without_name_should_not_500(fresh_session):
    """注册不传 name 不应 500。"""
    r = fresh_session.post(f"{BASE_URL}/api/user/register",
                           json={"password": "pass", "email": "x@y.com"},
                           timeout=10)
    assert r.status_code == 200
    assert r.json()["success"] is False


def test_register_without_password_should_not_500(fresh_session):
    """注册不传 password 不应 500。"""
    r = fresh_session.post(f"{BASE_URL}/api/user/register",
                           json={"name": "no_pwd_user", "email": "x@y.com"},
                           timeout=10)
    assert r.status_code == 200
    assert r.json()["success"] is False


def test_login_without_password_should_not_500(fresh_session):
    """登录不传 password 不应 500。"""
    r = fresh_session.post(f"{BASE_URL}/api/user/login",
                           json={"name": "someone"},
                           timeout=10)
    assert r.status_code == 200


def test_login_sql_injection_name(fresh_session):
    """SQL 注入用户名不应泄露数据。"""
    r = fresh_session.post(f"{BASE_URL}/api/user/login",
                           json={"name": "' OR 1=1--", "password": "x"},
                           timeout=10)
    assert r.json()["success"] is False


def test_register_sql_injection_name_safe(fresh_session):
    """注册时 SQL 注入用户名安全处理。"""
    r = fresh_session.post(f"{BASE_URL}/api/user/register",
                           json={"name": "test'; DROP TABLE user;--",
                                 "password": "pass", "email": "sqli@test.com"},
                           timeout=10)
    # 不应 500，不应真的删表
    assert r.status_code == 200
