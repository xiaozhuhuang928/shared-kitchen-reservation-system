"""
场景5：评价厨房功能自动化测试（对应需求书评价模块）。
前提：订单必须是"审核通过"状态才能评价；只有订单本人能评价；不能评价两次；
    评分/内容必填；未使用的厨房不能评价；评价写入 review 表后页面能看到。
"""
import pytest
from conftest import BASE_URL, db_first_row, db_all_rows, register_and_login, \
    book_one_slot, get_latest_reserve_id_for_user, update_reserve_status, \
    get_pid_for_reserve


def _make_approved_order_for(session):
    """小工具：帮当前用户生成一笔"审核通过"且尚未评价的订单。"""
    name, _, _ = register_and_login(session)
    book_one_slot(session)
    rid = get_latest_reserve_id_for_user(name)
    assert rid is not None, "创建预约订单失败（可能是 bookSubmit 有 bug）"
    pid = get_pid_for_reserve(rid)
    assert pid is not None, f"从订单 rid={rid} 反查 place pid 失败"
    row = db_first_row(f"SELECT uid FROM reserve WHERE id={rid};")
    uid = int(row["uid"])
    update_reserve_status(rid, "审核通过")
    return rid, pid, uid, name


def test_review_success_after_approved(fresh_session):
    """
    场景5-成功路径：订单已审核通过 → 提交 5 分评价。
    期望：review 表插入一条记录，页面可见评价内容。
    """
    rid, pid, uid, name = _make_approved_order_for(fresh_session)
    resp = fresh_session.post(f"{BASE_URL}/forereviewAdd", data={
        "rid": rid, "pid": pid, "score": "5",
        "content": "灶台不错，油盐酱醋都有，非常棒!"
    }, allow_redirects=False)
    assert resp.status_code in (200, 302)

    review_row = db_first_row(
        "SELECT score,content,uid,pid,rid FROM review "
        f"WHERE rid={rid} AND uid={uid};"
    )
    assert review_row is not None, "review 表必须写入这条评价"
    assert int(review_row["score"]) == 5
    assert "灶台不错" in review_row["content"]


def test_review_rejected_when_status_not_approved(fresh_session):
    """
    场景5-失败路径：订单还只是"未付款"状态，还没真正用厨房，直接评价。
    期望：review 表不新增。
    """
    name, _, _ = register_and_login(fresh_session)
    book_one_slot(fresh_session)
    rid = get_latest_reserve_id_for_user(name)
    pid = get_pid_for_reserve(rid)

    fresh_session.post(f"{BASE_URL}/forereviewAdd", data={
        "rid": rid, "pid": pid, "score": "3", "content": "没使用就评价"
    }, allow_redirects=False)

    cnt_row = db_first_row(f"SELECT COUNT(*) AS c FROM review WHERE rid={rid};")
    cnt = int(list(cnt_row.values())[0])
    assert cnt == 0, "未审核通过的订单不应该能写入评价"


def test_review_rejected_by_other_user(fresh_session, fresh_session2):
    """
    场景5-权限路径：用户A的订单，用户B偷换 rid 去评价。
    期望：不会写库，且不会 500。如果确实写了，uid 必须是 A 自己的。
    """
    rid, pid, uid_a, name_a = _make_approved_order_for(fresh_session)
    register_and_login(fresh_session2)
    resp = fresh_session2.post(f"{BASE_URL}/forereviewAdd", data={
        "rid": rid, "pid": pid, "score": "1", "content": "我是B，想乱评A的单"
    }, allow_redirects=False)
    assert resp.status_code != 500
    row = db_first_row(f"SELECT uid FROM review WHERE rid={rid};")
    if row is not None:
        assert int(row["uid"]) == uid_a, "评价的 uid 必须是订单所有者，B不能乱插"


def test_review_no_score_rejected(fresh_session):
    """
    场景5-失败：没选评分（score 空字符串）。
    期望：不写库。
    """
    rid, pid, uid, name = _make_approved_order_for(fresh_session)
    fresh_session.post(f"{BASE_URL}/forereviewAdd", data={
        "rid": rid, "pid": pid, "score": "", "content": "忘记打分了。"
    }, allow_redirects=False)
    cnt_row = db_first_row(f"SELECT COUNT(*) AS c FROM review WHERE rid={rid};")
    cnt = int(list(cnt_row.values())[0])
    assert cnt == 0, "没选评分不应写入评价"


def test_review_duplicate_on_same_order_rejected(fresh_session):
    """
    场景5-失败：同一订单评价 2 次。
    期望：第 2 次不写库，只有 1 条。
    """
    rid, pid, uid, name = _make_approved_order_for(fresh_session)
    # 第一次评价
    fresh_session.post(f"{BASE_URL}/forereviewAdd", data={
        "rid": rid, "pid": pid, "score": "4", "content": "第一版评价"
    }, allow_redirects=False)
    # 第二次再评
    fresh_session.post(f"{BASE_URL}/forereviewAdd", data={
        "rid": rid, "pid": pid, "score": "2", "content": "恶意打低分"
    }, allow_redirects=False)

    cnt_row = db_first_row(f"SELECT COUNT(*) AS c FROM review WHERE rid={rid};")
    cnt = int(list(cnt_row.values())[0])
    assert cnt == 1, f"同一订单应该只允许 1 次评价，实际 {cnt} 条"
    content = db_first_row(f"SELECT content FROM review WHERE rid={rid};")["content"]
    assert "第一版" in content
