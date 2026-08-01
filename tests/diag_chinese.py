"""
诊断脚本：搞清楚中文用户名注册到底发生了什么。
不走 cleanup，跑完手动查 DB 看真实落库内容。
"""
import uuid
import requests
from conftest import BASE_URL, TEST_EMAIL_PREFIX, db_query

s = requests.Session()

cn_name = f"诊断用户{uuid.uuid4().hex[:6]}"
email = TEST_EMAIL_PREFIX + "diag_" + uuid.uuid4().hex[:6] + "@test.com"
pwd = "diag1234"

print(f"发送注册: name=[{cn_name}] (len={len(cn_name)})")
r = s.post(f"{BASE_URL}/foreregister",
           data={"name": cn_name, "password": pwd, "email": email},
           allow_redirects=False)
print(f"响应: status={r.status_code}, Location={r.headers.get('Location')}")

# 查 DB 看真实存的 name
rows = db_query(f"SELECT id, name, password, email FROM user WHERE email='{email}';")
print(f"DB 落库内容:\n{rows}")

# 对比：DB 里的 name 和原始中文名是否一致
# 提取 DB 里的 name 值（第二行，去掉表头）
lines = [l for l in rows.strip().split("\n") if l.strip()]
if len(lines) >= 2:
    db_name = lines[1].split("\t")[1]
    print(f"\n原始名=[{cn_name}]  DB名=[{db_name}]  一致={cn_name == db_name}")
    print(f"原始名 bytes(utf8)={cn_name.encode('utf-8')}")
    print(f"DB名   bytes(utf8)={db_name.encode('utf-8')}")

# 顺便验证：用同一个中文名走 /forelogin 能否登录成功
r2 = s.post(f"{BASE_URL}/forelogin",
            data={"name": cn_name, "password": pwd},
            allow_redirects=False)
print(f"\n中文名登录: status={r2.status_code}, Location={r2.headers.get('Location')}")
