"""支付服务客户端"""
from typing import Dict, Optional
from clients.base_client import BaseClient
from core.auth import JWTAuth
from core.logger import get_logger


logger = get_logger(__name__)


class PaymentClient(BaseClient):
    """支付服务客户端"""
    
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
        """支付服务登录（可能走统一鉴权）"""
        # 类似订单服务，可能复用 token
        resp = self.http_client.post(
            "/auth/verify",
            json={"username": username}
        )
        
        if resp.status_code == 200:
            data = resp.json()
            token = data.get("token") or data.get("verified_token")
            if token:
                self.set_token(token)
                return token
                
        logger.warning("Payment service doesn't support independent login")
        return None
        
    def create_payment(
        self,
        order_id: str,
        amount: int,
        payment_method: str = "alipay"
    ) -> Dict:
        """创建支付"""
        self.ensure_token()
        
        resp = self.http_client.post(
            "/payments",
            json={
                "order_id": order_id,
                "amount": amount,
                "payment_method": payment_method
            }
        )
        resp.raise_for_status()
        return resp.json()
    
    def get_payment(self, payment_id: str) -> Dict:
        """获取支付详情"""
        self.ensure_token()
        
        resp = self.http_client.get(f"/payments/{payment_id}")
        resp.raise_for_status()
        return resp.json()
    
    def pay_payment(self, payment_id: str, pay_data: Dict = None) -> Dict:
        """执行支付"""
        self.ensure_token()
        
        resp = self.http_client.post(
            f"/payments/{payment_id}/pay",
            json=pay_data or {}
        )
        resp.raise_for_status()
        return resp.json()
    
    def refund_payment(
        self,
        payment_id: str,
        amount: Optional[int] = None,
        reason: str = ""
    ) -> Dict:
        """申请退款"""
        self.ensure_token()
        
        data = {"reason": reason}
        if amount:
            data["amount"] = amount
            
        resp = self.http_client.post(
            f"/payments/{payment_id}/refund",
            json=data
        )
        resp.raise_for_status()
        return resp.json()
    
    def get_payment_status(self, payment_id: str) -> str:
        """获取支付状态"""
        self.ensure_token()
        
        resp = self.http_client.get(f"/payments/{payment_id}/status")
        resp.raise_for_status()
        return resp.json().get("status")
    
    def verify_payment(self, payment_id: str) -> bool:
        """验证支付是否成功"""
        self.ensure_token()
        
        resp = self.http_client.get(f"/payments/{payment_id}/verify")
        return resp.status_code == 200 and resp.json().get("valid", False)
    
    def get_payment_url(self, payment_id: str) -> str:
        """获取支付页面 URL"""
        self.ensure_token()
        
        resp = self.http_client.get(f"/payments/{payment_id}/url")
        resp.raise_for_status()
        return resp.json().get("url", "")
