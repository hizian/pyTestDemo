from fastapi import FastAPI, Cookie, Query, Body, Path as PathParam, Response
from pydantic import BaseModel
from typing import Optional

app = FastAPI(title="FastAPI Demo", description="接口参数传递方式演示")


# ============================================================
# Pydantic models for POST body
# ============================================================
class Item(BaseModel):
    name: str
    price: float
    description: Optional[str] = None


class UserInfo(BaseModel):
    username: str
    email: str
    age: Optional[int] = None


class LoginRequest(BaseModel):
    username: str
    password: str


# ============================================================
# GET 接口 - Path 参数
# ============================================================
@app.get("/items/{item_id}")
async def get_item_by_path(item_id: int = PathParam(..., description="商品ID", ge=1)):
    """GET 接口,使用 Path 参数传参"""
    return {"method": "GET", "param_type": "Path", "item_id": item_id}


# GET 接口 - 多个 Path 参数
@app.get("/users/{user_id}/orders/{order_id}")
async def get_user_order(
    user_id: int = PathParam(..., ge=1),
    order_id: str = PathParam(..., min_length=3),
):
    """GET 接口,使用多个 Path 参数"""
    return {
        "method": "GET",
        "param_type": "Path (多个)",
        "user_id": user_id,
        "order_id": order_id,
    }


# ============================================================
# GET 接口 - Query 参数
# ============================================================
@app.get("/search")
async def search_items(
    keyword: str = Query(..., description="搜索关键词", min_length=1),
    page: int = Query(1, ge=1, description="页码"),
    size: int = Query(10, ge=1, le=100, description="每页数量"),
    category: Optional[str] = Query(None, description="分类筛选"),
):
    """GET 接口,使用 Query 参数传参"""
    return {
        "method": "GET",
        "param_type": "Query",
        "keyword": keyword,
        "page": page,
        "size": size,
        "category": category,
    }


# ============================================================
# POST 接口 - Body (JSON) 参数
# ============================================================
@app.post("/items")
async def create_item(item: Item):
    """POST 接口,使用 Body (JSON) 传参"""
    return {
        "method": "POST",
        "param_type": "Body (JSON)",
        "item": item.model_dump(),
    }


# ============================================================
# POST 接口 - Body + Path + Query 混合参数
# ============================================================
@app.post("/items/{item_id}/update")
async def update_item(
    item_id: int = PathParam(..., ge=1),
    item: Item = Body(...),
    force: bool = Query(False, description="是否强制更新"),
):
    """POST 接口,混合使用 Path + Body + Query 参数"""
    return {
        "method": "POST",
        "param_type": "Path + Body + Query (混合)",
        "item_id": item_id,
        "item": item.model_dump(),
        "force": force,
    }


# ============================================================
# POST 接口 - 登录获取 Cookie
# ============================================================
# 模拟用户数据库
MOCK_USERS = {
    "admin": "admin123",
    "test": "test123",
}


@app.post("/login")
async def login(response: Response, login_data: LoginRequest = Body(...)):
    """POST 接口,登录成功后通过 Set-Cookie 返回 auth_token,后续请求携带该 Cookie 即可访问 /admin/* 接口"""
    expected_password = MOCK_USERS.get(login_data.username)
    if expected_password is None:
        return {"error": True, "message": "用户不存在"}
    if login_data.password != expected_password:
        return {"error": True, "message": "密码错误"}

    response.set_cookie(
        key="auth_token",
        value=AUTH_TOKEN,
        httponly=True,
        max_age=3600,
        samesite="lax",
    )
    return {
        "success": True,
        "message": "登录成功, auth_token Cookie 已设置,有效期 3600 秒",
        "username": login_data.username,
    }


# ============================================================
# POST 接口 - 需要指定 Cookie 才能访问
# ============================================================
AUTH_TOKEN = "secret-token-123456"


@app.post("/admin/users")
async def create_user(
    user: UserInfo = Body(...),
    auth_token: Optional[str] = Cookie(None, alias="auth_token"),
):
    """POST 接口,需要携带指定的 auth_token Cookie 才能访问"""
    if auth_token != AUTH_TOKEN:
        return {
            "error": True,
            "message": "未授权: auth_token Cookie 无效或缺失",
            "required_cookie": "auth_token=secret-token-123456",
        }
    return {
        "method": "POST (Cookie 认证)",
        "param_type": "Body + Cookie",
        "created_user": user.model_dump(),
    }


@app.post("/admin/items")
async def create_admin_item(
    item: Item = Body(...),
    auth_token: Optional[str] = Cookie(None, alias="auth_token"),
):
    """POST 接口,需要携带指定的 auth_token Cookie 才能创建商品"""
    if auth_token != AUTH_TOKEN:
        return {
            "error": True,
            "message": "未授权: auth_token Cookie 无效或缺失",
            "required_cookie": "auth_token=secret-token-123456",
        }
    return {
        "method": "POST (Cookie 认证)",
        "param_type": "Body + Cookie",
        "created_item": item.model_dump(),
    }


# ============================================================
# Root
# ============================================================
@app.get("/")
async def root():
    return {
        "app": "FastAPI Demo",
        "endpoints": {
            "GET /items/{item_id}": "Path 参数",
            "GET /users/{user_id}/orders/{order_id}": "多个 Path 参数",
            "GET /search": "Query 参数 (keyword, page, size, category)",
            "POST /items": "Body (JSON) 参数",
            "POST /items/{item_id}/update": "Path + Body + Query 混合参数",
            "POST /login": "Body (JSON) 登录获取 Cookie",
            "POST /admin/users": "Body + Cookie 认证",
            "POST /admin/items": "Body + Cookie 认证",
        },
    }


# ============================================================
# 接口调用方式 (打印到控制台)
# ============================================================
API_CALL_EXAMPLES = """
# ============================================================
# 依赖安装 & 启动命令
# ============================================================

## 安装依赖
pip3 install fastapi uvicorn

## 启动服务 (二选一)
python3 main.py
# 或者
uvicorn main:app --host 127.0.0.1 --port 8000 --reload

## Swagger 文档 (启动后浏览器访问)
http://127.0.0.1:8000/docs

# ============================================================
# 各接口调用方式
# ============================================================

## 1. GET /items/{item_id}  —  Path 参数
curl -X GET "http://127.0.0.1:8000/items/42"

## 2. GET /users/{user_id}/orders/{order_id}  —  多个 Path 参数
curl -X GET "http://127.0.0.1:8000/users/1/orders/ord-001"

## 3. GET /search  —  Query 参数 (中文需 URL 编码,或 curl 使用 --data-urlencode)
# 方式A: 手动将中文编码后拼接
curl -X GET "http://127.0.0.1:8000/search?keyword=%E6%89%8B%E6%9C%BA&page=1&size=20&category=%E7%94%B5%E5%AD%90"
# 方式B: 使用 --data-urlencode + -G 自动编码 (推荐)
curl -G "http://127.0.0.1:8000/search" \\
  --data-urlencode "keyword=手机" \\
  --data-urlencode "page=1" \\
  --data-urlencode "size=20" \\
  --data-urlencode "category=电子"

## 4. POST /items  —  Body (JSON) 参数
curl -X POST "http://127.0.0.1:8000/items" \\
  -H "Content-Type: application/json" \\
  -d '{"name": "iPhone", "price": 6999.0, "description": "最新款手机"}'

## 5. POST /items/{item_id}/update  —  Path + Body + Query 混合
curl -X POST "http://127.0.0.1:8000/items/42/update?force=true" \\
  -H "Content-Type: application/json" \\
  -d '{"name": "iPhone Pro", "price": 8999.0}'

## 6. POST /login  —  登录获取 Cookie (加 -v 查看响应头中的 Set-Cookie)
# -v 会打印完整的请求/响应头,能看到 Set-Cookie: auth_token=secret-token-123456
curl -v -X POST "http://127.0.0.1:8000/login" \\
  -H "Content-Type: application/json" \\
  -d '{"username": "admin", "password": "admin123"}'

## 7. POST /admin/users  —  Body + Cookie (先用 /login 获取 Cookie,或手动指定)
curl -X POST "http://127.0.0.1:8000/admin/users" \\
  -H "Content-Type: application/json" \\
  -b "auth_token=secret-token-123456" \\
  -d '{"username": "张三", "email": "zhangsan@example.com", "age": 28}'

## 7b. POST /admin/users  —  Body + Cookie (错误 Cookie,返回未授权)
curl -X POST "http://127.0.0.1:8000/admin/users" \\
  -H "Content-Type: application/json" \\
  -b "auth_token=wrong-token" \\
  -d '{"username": "李四", "email": "lisi@example.com"}'

## 8. POST /admin/items  —  Body + Cookie (正确 Cookie)
curl -X POST "http://127.0.0.1:8000/admin/items" \\
  -H "Content-Type: application/json" \\
  -b "auth_token=secret-token-123456" \\
  -d '{"name": "MacBook Pro", "price": 14999.0, "description": "笔记本电脑"}'

# ============================================================
# curl 一键流程: 登录 -> 用 Cookie 调 admin 接口
# ============================================================

# 步骤1: 登录并保存 Cookie 到文件
curl -X POST "http://127.0.0.1:8000/login" \\
  -H "Content-Type: application/json" \\
  -d '{"username": "admin", "password": "admin123"}' \\
  -c /tmp/cookies.txt

# 步骤2: 使用保存的 Cookie 调用 admin 接口
curl -X POST "http://127.0.0.1:8000/admin/users" \\
  -H "Content-Type: application/json" \\
  -b /tmp/cookies.txt \\
  -d '{"username": "张三", "email": "zhangsan@example.com", "age": 28}'

curl -X POST "http://127.0.0.1:8000/admin/items" \\
  -H "Content-Type: application/json" \\
  -b /tmp/cookies.txt \\
  -d '{"name": "MacBook Pro", "price": 14999.0, "description": "笔记本电脑"}'

# ============================================================
# Python requests 调用示例
# ============================================================
import requests

# 启动 session 自动管理 Cookie
s = requests.Session()

# 登录
r = s.post("http://127.0.0.1:8000/login", json={"username": "admin", "password": "admin123"})
print(r.json())  # {"success": true, ...}

# 登录后 session 自动携带 Cookie,直接调 admin 接口
r = s.post("http://127.0.0.1:8000/admin/users",
    json={"username": "张三", "email": "zs@example.com", "age": 28})
print(r.json())  # {"created_user": {...}}

# GET 接口
r = s.get("http://127.0.0.1:8000/items/42")
r = s.get("http://127.0.0.1:8000/search", params={"keyword": "手机", "page": 1})
"""


@app.on_event("startup")
async def startup():
    print(API_CALL_EXAMPLES)


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="127.0.0.1", port=8000)
