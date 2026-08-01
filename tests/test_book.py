"""
场景2：厨房预约功能自动化测试。
对应需求书：选择空闲时间段成功；重复预约失败；未输入必要信息失败；未登录不能预约；篡改金额无效。
"""
import requests
import pytest
from conftest import BASE_URL, db_query, register_and_login, book_one_slot, \
    find_available_psid_and_slot, get_latest_reserve_id_for_user


def test_book_success_creates_reserve(fresh_session):
    """
    场景2-成功路径：已登录用户选一个空闲时段，点击预约。
    期望：HTTP 302 到 forebook?flag=1；DB 中生成一笔 reserve 订单；
         对应 stadiumplanitem 状态变为"未付款"。
    """
    name, _, _ = register_and_login(fresh_session)

    pid, psid, item_id, unit_fare = find_available_psid_and_slot()
    data = {"pid": pid, "psid": psid, "fare": unit_fare,
            str(item_id): str(item_id)}
    resp = fresh_session.post(f"{BASE_URL}/forebookSubmit",
                              data=data, allow_redirects=False)

    # 1. 响应必须 302 跳 forebook?flag=1（成功标记）
    assert resp.status_code == 302, f"成功预约应 302 跳转，实际 {resp.status_code}"
    loc = resp.headers.get("Location", "")
    assert "flag=1" in loc, f"应带 flag=1 表示成功，实际 Location: {loc}"

    # 2. DB 必须新增一笔订单
    rid = get_latest_reserve_id_for_user(name)
    assert rid is not None, "用户的预约订单没有写入 reserve 表"

    # 3. stadiumplanitem 状态必须变成 "未付款"
    rows = db_query(f"SELECT status FROM stadiumplanitem WHERE id={item_id};")
    assert "未付款" in rows, \
        f"预约后的时段状态应为'未付款'，DB: {rows.strip()}"


def test_book_duplicate_slot_rejected(fresh_session):
    """
    场景2-失败路径：同一个已被预约的时段，再次点击。
    期望：返回 flag=3（时段被占用），不会再生成一笔新订单。
    """
    name, _, _ = register_and_login(fresh_session)
    result = book_one_slot(fresh_session)
    rid1 = get_latest_reserve_id_for_user(name)
    assert rid1 is not None

    # 第二次用完全相同的 item_id 再次提交（前端只靠 UI 变黄，但后端必须也拦）
    data = {"pid": result["pid"], "psid": result["psid"],
            "fare": result["unit_fare"], str(result["item_id"]): str(result["item_id"])}
    resp = fresh_session.post(f"{BASE_URL}/forebookSubmit",
                              data=data, allow_redirects=False)
    loc = resp.headers.get("Location", "")
    assert "flag=3" in loc, \
        f"重复预约应走 flag=3 拒绝，实际: {loc}"

    # 不能多生成订单
    rid2 = get_latest_reserve_id_for_user(name)
    assert rid2 == rid1, "重复预约不应生成额外订单"


def test_book_no_slots_rejected(fresh_session):
    """
    场景2-失败路径：没选任何时段就点提交（fare 传 0）。
    期望：flag=2（参数不对）。
    """
    register_and_login(fresh_session)
    pid, psid, _item_id, unit_fare = find_available_psid_and_slot()
    data = {"pid": pid, "psid": psid, "fare": 0}   # 没有时段 id
    resp = fresh_session.post(f"{BASE_URL}/forebookSubmit",
                              data=data, allow_redirects=False)
    assert resp.status_code == 302
    loc = resp.headers.get("Location", "")
    assert "flag=2" in loc, f"未选时段应走 flag=2，实际: {loc}"


def test_book_not_logged_in_redirect(fresh_session):
    """
    场景2-失败路径：没登录直接提交预约。
    期望：302 跳 forelogin（必须先登录才能预约）。
    """
    pid, psid, item_id, unit_fare = find_available_psid_and_slot()
    data = {"pid": pid, "psid": psid, "fare": unit_fare,
            str(item_id): str(item_id)}
    resp = fresh_session.post(f"{BASE_URL}/forebookSubmit",
                              data=data, allow_redirects=False)
    assert resp.status_code == 302
    loc = resp.headers.get("Location", "")
    assert "forelogin" in loc, f"未登录预约应跳 forelogin，实际: {loc}"


def test_book_tamper_fare_ignored(fresh_session):
    """
    安全用例：前端 hack 把 fare 传成 1 块（真实票价 20 元）。
    期望：后端根据 item 数量 * unitFare 重新计算，数据库里存的是原价，不是篡改值。
    """
    name, _, _ = register_and_login(fresh_session)
    pid, psid, item_id, unit_fare = find_available_psid_and_slot()
    # 恶意：fare 传成 1（远小于真实票价）
    data = {"pid": pid, "psid": psid, "fare": "1", str(item_id): str(item_id)}
    resp = fresh_session.post(f"{BASE_URL}/forebookSubmit",
                              data=data, allow_redirects=False)
    assert resp.status_code == 302

    rid = get_latest_reserve_id_for_user(name)
    rows = db_query(f"SELECT fare FROM reserve WHERE id={rid};")
    # 第二行是真实数据
    parts = rows.strip().split("\n")
    assert len(parts) >= 2
    actual_fare = int(parts[1].strip())
    assert actual_fare == unit_fare, \
        f"后端应对抗 fare 篡改。应存 {unit_fare}，实际 {actual_fare}"


def test_book_bad_pid_not_500(fresh_session):
    """
    鲁棒性：pid / psid 传非数字，不应 500。
    """
    register_and_login(fresh_session)
    resp = fresh_session.post(f"{BASE_URL}/forebookSubmit",
                              data={"pid": "abc", "psid": "x", "fare": "0"},
                              allow_redirects=False)
    assert resp.status_code != 500, "传非数字参数不应导致 500"
