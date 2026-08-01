"""
场景3：取消预约功能测试（Spring Boot 版）。
"""
import pytest
from conftest import BASE_URL, db_query, db_first_row, register_and_login, \
    book_one_slot, get_latest_reserve_id_for_user, update_reserve_status


def test_cancel_reserve_success_releases_slot(fresh_session):
    """取消成功：订单状态变"已删除" + 时段释放回"空闲"。"""
    name, _, _ = register_and_login(fresh_session)
    result = book_one_slot(fresh_session)
    rid = get_latest_reserve_id_for_user(name)
    assert rid is not None
    r = fresh_session.post(f"{BASE_URL}/api/reserve/cancel",
                           json={"rid": rid}, timeout=10)
    assert r.json()["success"] is True
    # 订单状态
    row = db_first_row(f"SELECT status FROM reserve WHERE id={rid};")
    assert row["status"] == "已删除"
    # 时段释放
    rows = db_query(f"SELECT status FROM stadiumplanitem WHERE id={result['item_id']};")
    assert "空闲" in rows


def test_cancel_reserve_wrong_owner_rejected(fresh_session, fresh_session2):
    """不能取消别人的订单。"""
    name, _, _ = register_and_login(fresh_session)
    book_one_slot(fresh_session)
    rid = get_latest_reserve_id_for_user(name)
    # session2 登录另一个用户
    register_and_login(fresh_session2)
    r = fresh_session2.post(f"{BASE_URL}/api/reserve/cancel",
                            json={"rid": rid}, timeout=10)
    assert r.json()["success"] is False
    # 订单状态不变
    row = db_first_row(f"SELECT status FROM reserve WHERE id={rid};")
    assert row["status"] == "未付款"


def test_cancel_reserve_approved_status_cannot_cancel(fresh_session):
    """审核通过的订单不能取消。"""
    name, _, _ = register_and_login(fresh_session)
    book_one_slot(fresh_session)
    rid = get_latest_reserve_id_for_user(name)
    # 手动改成审核通过
    update_reserve_status(rid, "审核通过")
    r = fresh_session.post(f"{BASE_URL}/api/reserve/cancel",
                           json={"rid": rid}, timeout=10)
    assert r.json()["success"] is False


def test_cancel_nonexistent_rid_not_500(fresh_session):
    """不存在的 rid 不应 500。"""
    register_and_login(fresh_session)
    r = fresh_session.post(f"{BASE_URL}/api/reserve/cancel",
                           json={"rid": 999999999}, timeout=10)
    assert r.status_code == 200
    assert r.json()["success"] is False
