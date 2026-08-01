"""
场景3：取消预约功能自动化测试。
对应需求书：预约成功后自己取消成功；超时/审核通过后不能取消；别人的订单不能取消；取消后 stadiumplanitem 回到"空闲"。
"""
import pytest
from conftest import BASE_URL, db_query, register_and_login, \
    find_available_psid_and_slot, get_latest_reserve_id_for_user, \
    update_reserve_status, book_one_slot


def test_cancel_reserve_success_releases_slot(fresh_session):
    """
    场景3-成功路径：创建订单→立即点击取消（未付款状态）。
    期望：HTTP 302 回到用户页；reserve.status = "已删除"; stadiumplanitem 回到"空闲"。
    """
    name, _, _ = register_and_login(fresh_session)
    pid, psid, item_id, unit_fare = find_available_psid_and_slot()
    data = {"pid": pid, "psid": psid, "fare": unit_fare,
            str(item_id): str(item_id)}
    fresh_session.post(f"{BASE_URL}/forebookSubmit", data=data,
                      allow_redirects=False)
    rid = get_latest_reserve_id_for_user(name)
    assert rid is not None

    # 取消
    resp = fresh_session.post(f"{BASE_URL}/foredeleteReserve",
                              data={"rid": rid}, allow_redirects=False)
    assert resp.status_code == 302

    # 状态变已删除
    rows = db_query(f"SELECT status FROM reserve WHERE id={rid};")
    assert "已删除" in rows, f"取消后订单状态应为已删除，DB: {rows.strip()}"

    # 对应时段回到空闲
    rows = db_query(f"SELECT status FROM stadiumplanitem WHERE id={item_id};")
    assert "空闲" in rows, f"取消后时段应回到空闲，DB: {rows.strip()}"


def test_cancel_reserve_wrong_owner_rejected(fresh_session, fresh_session2):
    """
    场景3-权限路径：A 用户的订单，B 用户调删除接口。
    期望：取消失败（带 deleteError），订单保持"未付款"。
    """
    # A 下订单
    name_a, _, _ = register_and_login(fresh_session)
    pid, psid, item_id, unit_fare = find_available_psid_and_slot()
    data = {"pid": pid, "psid": psid, "fare": unit_fare,
            str(item_id): str(item_id)}
    fresh_session.post(f"{BASE_URL}/forebookSubmit", data=data,
                       allow_redirects=False)
    rid = get_latest_reserve_id_for_user(name_a)

    # B 登录
    register_and_login(fresh_session2)
    resp = fresh_session2.post(f"{BASE_URL}/foredeleteReserve",
                               data={"rid": rid}, allow_redirects=False)
    # 不期望 500
    assert resp.status_code != 500
    # 订单应该保持 "未付款"（不会被 B 删掉）
    rows = db_query(f"SELECT status FROM reserve WHERE id={rid};")
    assert "未付款" in rows, \
        f"别人的订单不应被取消，DB: {rows.strip()}"


def test_cancel_reserve_approved_status_cannot_cancel(fresh_session):
    """
    场景3-失败路径：订单已"审核通过"（说明厨房已使用/正在使用），尝试取消。
    期望：带 deleteError 拒绝，状态保持"审核通过"。
    """
    name, _, _ = register_and_login(fresh_session)
    result = book_one_slot(fresh_session)
    rid = get_latest_reserve_id_for_user(name)
    # 模拟后台审核通过
    update_reserve_status(rid, "审核通过")

    resp = fresh_session.post(f"{BASE_URL}/foredeleteReserve",
                              data={"rid": rid}, allow_redirects=False)
    # 正常取消走 redirect=302；被 deleteError 拒绝时走 forward=200，两种都算接受
    assert resp.status_code in (200, 302), f"取消审核通过订单状态码异常: {resp.status_code}"
    rows = db_query(f"SELECT status FROM reserve WHERE id={rid};")
    assert "审核通过" in rows


def test_cancel_nonexistent_rid_not_500(fresh_session):
    """
    鲁棒性：取消一个不存在的 rid。
    期望：不会 500。
    """
    register_and_login(fresh_session)
    resp = fresh_session.post(f"{BASE_URL}/foredeleteReserve",
                            data={"rid": 999999999}, allow_redirects=False)
    assert resp.status_code != 500
