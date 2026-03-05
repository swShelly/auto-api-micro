"""订单服务客户端"""
from typing import Dict, Optional, List
from clients.base_client import BaseClient
from core.auth import JWTAuth
from core.logger import get_logger


logger = get_logger(__name__)


class OrderClient(BaseClient):
    """订单服务客户端"""
    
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
        """订单服务登录（可能走统一鉴权）"""
        # 订单服务可能复用用户服务的 token
        resp = self.http_client.post(
            "/auth/verify",
            json={"username": username}
        )
        
        if resp.status_code == 200:
            # 可能返回新 token 或确认有效
            data = resp.json()
            token = data.get("token") or data.get("verified_token")
            if token:
                self.set_token(token)
                return token
                
        # 如果不支持独立登录，使用用户服务的 token
        logger.warning("Order service doesn't support independent login, using user token")
        return None
        
    def create_order(self, order_data: Dict) -> Dict:
        """创建订单"""
        self.ensure_token()
        
        resp = self.http_client.post(
            "/orders",
            json=order_data
        )
        resp.raise_for_status()
        return resp.json()
    
    def get_order(self, order_id: str) -> Dict:
        """获取订单详情"""
        self.ensure_token()
        
        resp = self.http_client.get(f"/orders/{order_id}")
        resp.raise_for_status()
        return resp.json()
    
    def list_orders(
        self,
        user_id: Optional[str] = None,
        status: Optional[str] = None,
        page: int = 1,
        page_size: int = 20
    ) -> List[Dict]:
        """获取订单列表"""
        self.ensure_token()
        
        params = {"page": page, "page_size": page_size}
        if user_id:
            params["user_id"] = user_id
        if status:
            params["status"] = status
            
        resp = self.http_client.get("/orders", params=params)
        resp.raise_for_status()
        return resp.json().get("data", [])
    
    def cancel_order(self, order_id: str, reason: str = "") -> bool:
        """取消订单"""
        self.ensure_token()
        
        resp = self.http_client.post(
            f"/orders/{order_id}/cancel",
            json={"reason": reason}
        )
        return resp.status_code == 200
    
    def pay_order(self, order_id: str, payment_method: str = "alipay") -> Dict:
        """支付订单"""
        self.ensure_token()
        
        resp = self.http_client.post(
            f"/orders/{order_id}/pay",
            json={"payment_method": payment_method}
        )
        resp.raise_for_status()
        return resp.json()
    
    def confirm_order(self, order_id: str) -> bool:
        """确认收货"""
        self.ensure_token()
        
        resp = self.http_client.post(f"/orders/{order_id}/confirm")
        return resp.status_code == 200
    
    def get_order_status(self, order_id: str) -> str:
        """获取订单状态"""
        self.ensure_token()
        
        resp = self.http_client.get(f"/orders/{order_id}/status")
        resp.raise_for_status()
        return resp.json().get("status")
