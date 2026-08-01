"""
场景4：查看预约记录（foreuser 页面）自动化测试。
对应需求书：登录后看到自己的订单，不能看到别人的；未登录跳登录；已取消订单可见。
"""
import re
import pytest
from conftest import BASE_URL, db_query, register_and_login, book_one_slot, \
    get_latest_reserve_id_for_user


def test_view_own_reserve_visible_on_user_page(fresh_session):
    """
    场景4-成功路径：下了 1 笔订单，登录 foreuser 页面 HTML 里能查到该订单 id。
    """
    name, _, _ = register_and_login(fresh_session)
    book_one_slot(fresh_session)
    rid = get_latest_reserve_id_for_user(name)
    assert rid is not None

    resp = fresh_session.get(f"{BASE_URL}/foreuser")
    assert resp.status_code == 200
    html = resp.text
    # 页面里会通过 input 传 rid 给 JS（例如 <input type="hidden" name="rid" value="123">）
    # 或者通过 del(${order.id} , ...) 这类 JS 暴露出来。
    assert str(rid) in html, \
        f"自己的订单 id={rid} 应该出现在 foreuser 页面里（方便前端后续删除/支付）"


def test_view_not_logged_in_redirect(fresh_session):
    """
    场景4-失败路径：未登录访问 foreuser。
    期望：302 跳 forelogin（由拦截器完成）。
    """
    resp = fresh_session.get(f"{BASE_URL}/foreuser", allow_redirects=False)
    # ForeServlet user() 里 return "@forelogin"; 对 BaseForeServlet 来说@前缀=redirect
    assert resp.status_code == 302
    loc = resp.headers.get("Location", "")
    assert "forelogin" in loc


def test_view_cancelled_order_still_in_history(fresh_session):
    """
    场景4-历史可见性：取消的订单也应该出现在"我的预约"里（status=已删除）。
    需求：包括"已预约、已取消和即将开始的预约"。
    """
    name, _, _ = register_and_login(fresh_session)
    book_one_slot(fresh_session)
    rid = get_latest_reserve_id_for_user(name)
    # 先取消
    fresh_session.post(f"{BASE_URL}/foredeleteReserve",
                       data={"rid": rid}, allow_redirects=False)
    resp = fresh_session.get(f"{BASE_URL}/foreuser")
    assert resp.status_code == 200
    assert str(rid) in resp.text, \
        "已取消的订单也应该出现在预约记录里（列表里有）"
    assert "已删除" in resp.text or "取消" in resp.text, \
        "记录应显示订单已取消的状态文字"


def test_cannot_see_other_users_reserve(fresh_session, fresh_session2):
    """
    场景4-隐私：A 下的订单 id，不应出现在 B 的 foreuser 页面里。
    """
    # A 下单
    name_a, _, _ = register_and_login(fresh_session)
    book_one_slot(fresh_session)
    rid_a = get_latest_reserve_id_for_user(name_a)

    # B 看自己的页
    register_and_login(fresh_session2)
    resp = fresh_session2.get(f"{BASE_URL}/foreuser")
    assert resp.status_code == 200
    # B 自己的页里不应该看到 rid_a
    # 保险起见：通过 DB 校验 B 根本不是这个订单的 owner，再加上字符串检查
    rows = db_query("SELECT u.name FROM reserve r JOIN user u ON u.id=r.uid "
                    f"WHERE r.id={rid_a};")
    owner = rows.strip().split("\n")[1]
    assert name_a == owner
    # 最后，用严格的正则排除"以 rid 作为 JS 参数出现"
    html = resp.text
    pattern = re.compile(r"del\(\s*" + str(rid_a) + r"\s*[,)]")
    assert not pattern.search(html), \
        f"B 的页面里不应出现 A 订单 {rid_a} 的删除按钮或引用"
