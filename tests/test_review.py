"""
场景5：评价厨房功能测试（Spring Boot 版）。
"""
import pytest
from conftest import BASE_URL, db_first_row, register_and_login, \
    book_one_slot, get_latest_reserve_id_for_user, update_reserve_status, \
    get_pid_for_reserve


def _make_approved_order_for(session):
    """创建一笔"审核通过"的订单，用于评价测试。返回 (rid, pid, uid, name)。"""
    name, _, _ = register_and_login(session)
    book_one_slot(session)
    rid = get_latest_reserve_id_for_user(name)
    assert rid is not None, "创建预约订单失败"
    # 手动改成审核通过（模拟管理员审核）
    update_reserve_status(rid, "审核通过")
    # 查 pid
    pid = get_pid_for_reserve(rid)
    # 查 uid
    row = db_first_row(f"SELECT uid FROM reserve WHERE id={rid};")
    uid = int(row["uid"])
    return rid, pid, uid, name


def test_review_success_after_approved(fresh_session):
    """审核通过后能评价。"""
    rid, pid, uid, name = _make_approved_order_for(fresh_session)
    r = fresh_session.post(f"{BASE_URL}/api/review/add",
                           json={"rid": rid, "score": 5, "content": "厨房很干净"},
                           timeout=10)
    assert r.json()["success"] is True, f"评价应成功: {r.json()}"
    # DB 验证
    row = db_first_row(f"SELECT * FROM review WHERE rid={rid};")
    assert row is not None
    assert row["score"] == "5"
    assert row["content"] == "厨房很干净"


def test_review_rejected_when_status_not_approved(fresh_session):
    """未审核通过（未付款）的订单不能评价。"""
    name, _, _ = register_and_login(fresh_session)
    book_one_slot(fresh_session)
    rid = get_latest_reserve_id_for_user(name)
    r = fresh_session.post(f"{BASE_URL}/api/review/add",
                           json={"rid": rid, "score": 3, "content": "test"},
                           timeout=10)
    assert r.json()["success"] is False


def test_review_rejected_by_other_user(fresh_session, fresh_session2):
    """不能评价别人的订单。"""
    rid, pid, uid, name = _make_approved_order_for(fresh_session)
    # session2 登录另一个用户
    register_and_login(fresh_session2)
    r = fresh_session2.post(f"{BASE_URL}/api/review/add",
                            json={"rid": rid, "score": 5, "content": "test"},
                            timeout=10)
    assert r.json()["success"] is False


def test_review_no_score_rejected(fresh_session):
    """没评分被拒绝。"""
    rid, pid, uid, name = _make_approved_order_for(fresh_session)
    r = fresh_session.post(f"{BASE_URL}/api/review/add",
                           json={"rid": rid, "content": "test"},
                           timeout=10)
    assert r.json()["success"] is False


def test_review_duplicate_on_same_order_rejected(fresh_session):
    """同一订单不能评价 2 次。"""
    rid, pid, uid, name = _make_approved_order_for(fresh_session)
    fresh_session.post(f"{BASE_URL}/api/review/add",
                       json={"rid": rid, "score": 5, "content": "第一次评价"},
                       timeout=10)
    r = fresh_session.post(f"{BASE_URL}/api/review/add",
                           json={"rid": rid, "score": 4, "content": "第二次评价"},
                           timeout=10)
    assert r.json()["success"] is False, "同一订单不能重复评价"
