"""
场景1：用户注册功能测试（Spring Boot 版）。
"""
import pytest
from conftest import BASE_URL, db_first_row, unique_name, unique_chinese_name, \
    TEST_EMAIL_PREFIX
import uuid


def test_register_english_success(fresh_session):
    """英文用户名注册成功。"""
    name = unique_name("reg")
    email = TEST_EMAIL_PREFIX + uuid.uuid4().hex[:8] + "@test.com"
    r = fresh_session.post(f"{BASE_URL}/api/user/register",
                           json={"name": name, "password": "pass1234", "email": email},
                           timeout=10)
    data = r.json()
    assert data["success"] is True, f"注册应成功: {data}"
    # DB 验证
    row = db_first_row(f"SELECT name FROM user WHERE email='{email}';")
    assert row is not None and row["name"] == name


def test_register_not_auto_login(fresh_session):
    """注册后不应自动登录。"""
    name = unique_name("reg")
    email = TEST_EMAIL_PREFIX + uuid.uuid4().hex[:8] + "@test.com"
    fresh_session.post(f"{BASE_URL}/api/user/register",
                       json={"name": name, "password": "pass1234", "email": email},
                       timeout=10)
    r = fresh_session.get(f"{BASE_URL}/api/user/check-login", timeout=10)
    assert r.json()["success"] is False, "注册后不应自动登录"


def test_register_then_manual_login(fresh_session):
    """注册 → 手动登录 → 检查登录态。"""
    name = unique_name("reg")
    email = TEST_EMAIL_PREFIX + uuid.uuid4().hex[:8] + "@test.com"
    fresh_session.post(f"{BASE_URL}/api/user/register",
                       json={"name": name, "password": "pass1234", "email": email},
                       timeout=10)
    r = fresh_session.post(f"{BASE_URL}/api/user/login",
                           json={"name": name, "password": "pass1234"},
                           timeout=10)
    assert r.json()["success"] is True
    r = fresh_session.get(f"{BASE_URL}/api/user/check-login", timeout=10)
    assert r.json()["success"] is True


def test_register_duplicate_name(fresh_session):
    """重复用户名注册失败。"""
    name = unique_name("dup")
    email1 = TEST_EMAIL_PREFIX + uuid.uuid4().hex[:8] + "@test.com"
    fresh_session.post(f"{BASE_URL}/api/user/register",
                       json={"name": name, "password": "pass1234", "email": email1},
                       timeout=10)
    email2 = TEST_EMAIL_PREFIX + uuid.uuid4().hex[:8] + "@test.com"
    r = fresh_session.post(f"{BASE_URL}/api/user/register",
                           json={"name": name, "password": "pass1234", "email": email2},
                           timeout=10)
    assert r.json()["success"] is False, "重复用户名应注册失败"


def test_register_chinese_name_stored_correctly(fresh_session):
    """中文用户名正确落库。"""
    name = unique_chinese_name()
    email = TEST_EMAIL_PREFIX + uuid.uuid4().hex[:8] + "@test.com"
    r = fresh_session.post(f"{BASE_URL}/api/user/register",
                           json={"name": name, "password": "pass1234", "email": email},
                           timeout=10)
    assert r.json()["success"] is True
    row = db_first_row(f"SELECT name FROM user WHERE email='{email}';")
    assert row is not None and row["name"] == name, f"中文用户名应正确存储: {row}"


def test_register_two_different_chinese_names_not_collide(fresh_session):
    """两个不同的中文名不碰撞。"""
    name1 = unique_chinese_name()
    name2 = unique_chinese_name()
    email1 = TEST_EMAIL_PREFIX + uuid.uuid4().hex[:8] + "@test.com"
    email2 = TEST_EMAIL_PREFIX + uuid.uuid4().hex[:8] + "@test.com"
    fresh_session.post(f"{BASE_URL}/api/user/register",
                       json={"name": name1, "password": "pass1234", "email": email1},
                       timeout=10)
    r = fresh_session.post(f"{BASE_URL}/api/user/register",
                           json={"name": name2, "password": "pass1234", "email": email2},
                           timeout=10)
    assert r.json()["success"] is True, "不同中文名不应碰撞"
