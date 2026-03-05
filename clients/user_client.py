"""用户服务客户端"""
from typing import Dict, Optional, List
from clients.base_client import BaseClient
from core.auth import JWTAuth
from core.logger import get_logger


logger = get_logger(__name__)


class UserClient(BaseClient):
    """用户服务客户端"""
    
    def __init__(
        self,
        base_url: str,
        jwt_auth: JWTAuth,
        timeout: int = 30,
        common_headers: dict = None
    ):
        super().__init__(base_url, jwt_auth, timeout, common_headers)
        self.jwt_auth = jwt_auth
        
    def login(self, username: str, password: str) -> str:
        """用户登录"""
        resp = self.http_client.post(
            "/auth/login",
            json={
                "username": username,
                "password": password
            }
        )
        
        if resp.status_code == 200:
            data = resp.json()
            token = data.get("token")
            if token:
                self.set_token(token)
                logger.info(f"User logged in: {username}")
                return token
            else:
                logger.error(f"Login response has no token: {data}")
        else:
            logger.error(f"Login failed: {resp.status_code} - {resp.text}")
            
        resp.raise_for_status()
        
    def get_user_info(self, user_id: str) -> Dict:
        """获取用户信息"""
        self.ensure_token()
        
        resp = self.http_client.get(f"/users/{user_id}")
        resp.raise_for_status()
        return resp.json()
    
    def get_current_user(self) -> Dict:
        """获取当前登录用户信息"""
        self.ensure_token()
        
        resp = self.http_client.get("/users/me")
        resp.raise_for_status()
        return resp.json()
    
    def create_user(self, user_data: Dict) -> Dict:
        """创建用户"""
        self.ensure_token()
        
        resp = self.http_client.post(
            "/users",
            json=user_data
        )
        resp.raise_for_status()
        return resp.json()
    
    def update_user(self, user_id: str, user_data: Dict) -> Dict:
        """更新用户"""
        self.ensure_token()
        
        resp = self.http_client.put(
            f"/users/{user_id}",
            json=user_data
        )
        resp.raise_for_status()
        return resp.json()
    
    def delete_user(self, user_id: str) -> bool:
        """删除用户"""
        self.ensure_token()
        
        resp = self.http_client.delete(f"/users/{user_id}")
        return resp.status_code == 204
    
    def list_users(self, page: int = 1, page_size: int = 20) -> List[Dict]:
        """获取用户列表"""
        self.ensure_token()
        
        resp = self.http_client.get(
            "/users",
            params={"page": page, "page_size": page_size}
        )
        resp.raise_for_status()
        return resp.json().get("data", [])
    
    def change_password(self, old_password: str, new_password: str) -> bool:
        """修改密码"""
        self.ensure_token()
        
        resp = self.http_client.post(
            "/users/password",
            json={
                "old_password": old_password,
                "new_password": new_password
            }
        )
        return resp.status_code == 200
    
    def bind_phone(self, phone: str, code: str) -> bool:
        """绑定手机号"""
        self.ensure_token()
        
        resp = self.http_client.post(
            "/users/phone/bind",
            json={
                "phone": phone,
                "code": code
            }
        )
        return resp.status_code == 200
