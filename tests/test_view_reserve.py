"""
场景4：查看预约记录功能测试（Spring Boot 版）。
"""
import pytest
from conftest import BASE_URL, register_and_login, book_one_slot, \
    get_latest_reserve_id_for_user, update_reserve_status


def test_view_own_reserve_visible(fresh_session):
    """自己的订单可见。"""
    name, _, _ = register_and_login(fresh_session)
    book_one_slot(fresh_session)
    rid = get_latest_reserve_id_for_user(name)
    r = fresh_session.get(f"{BASE_URL}/api/reserve/list", timeout=10)
    data = r.json()
    assert data["success"] is True
    # 订单列表里应该有这个 rid
    reserve_list = data["data"]["reserveList"]
    found = any(r["id"] == rid for r in reserve_list)
    assert found, f"订单 {rid} 应出现在预约记录里"


def test_view_not_logged_in_rejected(fresh_session):
    """未登录不能查看。"""
    r = fresh_session.get(f"{BASE_URL}/api/reserve/list", timeout=10)
    assert r.json()["success"] is False


def test_view_cancelled_order_still_in_history(fresh_session):
    """已取消的订单仍在历史记录里。"""
    name, _, _ = register_and_login(fresh_session)
    book_one_slot(fresh_session)
    rid = get_latest_reserve_id_for_user(name)
    # 取消
    fresh_session.post(f"{BASE_URL}/api/reserve/cancel",
                       json={"rid": rid}, timeout=10)
    # 查看记录
    r = fresh_session.get(f"{BASE_URL}/api/reserve/list", timeout=10)
    reserve_list = r.json()["data"]["reserveList"]
    found = any(r["id"] == rid for r in reserve_list)
    assert found, "已取消的订单仍应在历史记录里"


def test_cannot_see_other_users_reserve(fresh_session, fresh_session2):
    """看不到别人的订单。"""
    name1, _, _ = register_and_login(fresh_session)
    book_one_slot(fresh_session)
    rid = get_latest_reserve_id_for_user(name1)
    # session2 登录另一个用户
    register_and_login(fresh_session2)
    r = fresh_session2.get(f"{BASE_URL}/api/reserve/list", timeout=10)
    reserve_list = r.json()["data"]["reserveList"]
    found = any(r["id"] == rid for r in reserve_list)
    assert not found, "不应看到别人的订单"
