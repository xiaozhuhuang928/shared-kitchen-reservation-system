"""
场景2：厨房预约功能测试（Spring Boot 版）。
"""
import pytest
from conftest import BASE_URL, db_query, db_first_row, register_and_login, \
    book_one_slot, find_available_psid_and_slot, get_latest_reserve_id_for_user


def test_book_success_creates_reserve(fresh_session):
    """成功预约：订单落库 + 时段变"未付款" + personCount/contact 正确。"""
    name, _, _ = register_and_login(fresh_session)
    pid, psid, item_id, unit_fare = find_available_psid_and_slot()
    r = fresh_session.post(f"{BASE_URL}/api/book/submit",
                           json={"pid": pid, "psid": psid, "fare": unit_fare,
                                 "itemIds": [item_id],
                                 "personCount": 3, "contact": "13800138000"},
                           timeout=10)
    data = r.json()
    assert data["success"] is True, f"预约应成功: {data}"
    rid = get_latest_reserve_id_for_user(name)
    assert rid is not None
    # 时段状态
    rows = db_query(f"SELECT status FROM stadiumplanitem WHERE id={item_id};")
    assert "未付款" in rows
    # personCount 和 contact 落库
    row = db_first_row(f"SELECT person_count, contact FROM reserve WHERE id={rid};")
    assert row["person_count"] == "3"
    assert row["contact"] == "13800138000"


def test_book_duplicate_slot_rejected(fresh_session):
    """重复预约同一时段被拒绝。"""
    name, _, _ = register_and_login(fresh_session)
    result = book_one_slot(fresh_session)
    rid1 = get_latest_reserve_id_for_user(name)
    r = fresh_session.post(f"{BASE_URL}/api/book/submit",
                           json={"pid": result["pid"], "psid": result["psid"],
                                 "fare": result["unit_fare"],
                                 "itemIds": [result["item_id"]],
                                 "personCount": 2, "contact": "13900139000"},
                           timeout=10)
    assert r.json()["success"] is False, "重复预约应失败"
    rid2 = get_latest_reserve_id_for_user(name)
    assert rid2 == rid1, "不应生成额外订单"


def test_book_no_slots_rejected(fresh_session):
    """没选时段被拒绝。"""
    register_and_login(fresh_session)
    pid, psid, _, unit_fare = find_available_psid_and_slot()
    r = fresh_session.post(f"{BASE_URL}/api/book/submit",
                           json={"pid": pid, "psid": psid, "fare": unit_fare,
                                 "itemIds": [],
                                 "personCount": 3, "contact": "13800138000"},
                           timeout=10)
    assert r.json()["success"] is False


def test_book_not_logged_in_rejected(fresh_session):
    """未登录不能预约。"""
    pid, psid, item_id, unit_fare = find_available_psid_and_slot()
    r = fresh_session.post(f"{BASE_URL}/api/book/submit",
                           json={"pid": pid, "psid": psid, "fare": unit_fare,
                                 "itemIds": [item_id],
                                 "personCount": 3, "contact": "13800138000"},
                           timeout=10)
    assert r.json()["success"] is False


def test_book_tamper_fare_ignored(fresh_session):
    """篡改金额无效，后端按原价计算。"""
    name, _, _ = register_and_login(fresh_session)
    pid, psid, item_id, unit_fare = find_available_psid_and_slot()
    fresh_session.post(f"{BASE_URL}/api/book/submit",
                      json={"pid": pid, "psid": psid, "fare": 1,
                            "itemIds": [item_id],
                            "personCount": 3, "contact": "13800138000"},
                      timeout=10)
    rid = get_latest_reserve_id_for_user(name)
    row = db_first_row(f"SELECT fare FROM reserve WHERE id={rid};")
    assert int(row["fare"]) == unit_fare, "后端应按原价计算"


def test_book_missing_person_count_rejected(fresh_session):
    """缺少预约人数被拒绝。"""
    name, _, _ = register_and_login(fresh_session)
    pid, psid, item_id, unit_fare = find_available_psid_and_slot()
    r = fresh_session.post(f"{BASE_URL}/api/book/submit",
                           json={"pid": pid, "psid": psid, "fare": unit_fare,
                                 "itemIds": [item_id],
                                 "contact": "13800138000"},
                           timeout=10)
    assert r.json()["success"] is False
    assert get_latest_reserve_id_for_user(name) is None


def test_book_missing_contact_rejected(fresh_session):
    """缺少联系方式被拒绝。"""
    name, _, _ = register_and_login(fresh_session)
    pid, psid, item_id, unit_fare = find_available_psid_and_slot()
    r = fresh_session.post(f"{BASE_URL}/api/book/submit",
                           json={"pid": pid, "psid": psid, "fare": unit_fare,
                                 "itemIds": [item_id],
                                 "personCount": 3},
                           timeout=10)
    assert r.json()["success"] is False
    assert get_latest_reserve_id_for_user(name) is None


def test_book_invalid_person_count_rejected(fresh_session):
    """预约人数非数字/0/负数被拒绝。"""
    name, _, _ = register_and_login(fresh_session)
    pid, psid, item_id, unit_fare = find_available_psid_and_slot()
    for bad_count in [0, -1, 999]:
        r = fresh_session.post(f"{BASE_URL}/api/book/submit",
                               json={"pid": pid, "psid": psid, "fare": unit_fare,
                                     "itemIds": [item_id],
                                     "personCount": bad_count, "contact": "13800138000"},
                               timeout=10)
        assert r.json()["success"] is False, f"personCount={bad_count} 应拒绝"


def test_book_contact_too_short_rejected(fresh_session):
    """联系方式太短被拒绝。"""
    name, _, _ = register_and_login(fresh_session)
    pid, psid, item_id, unit_fare = find_available_psid_and_slot()
    r = fresh_session.post(f"{BASE_URL}/api/book/submit",
                           json={"pid": pid, "psid": psid, "fare": unit_fare,
                                 "itemIds": [item_id],
                                 "personCount": 3, "contact": "123"},
                           timeout=10)
    assert r.json()["success"] is False
