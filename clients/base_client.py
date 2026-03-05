"""基础客户端"""
from core.http_client import HTTPClient
from core.auth import JWTAuth
from core.logger import get_logger


logger = get_logger(__name__)


class BaseClient:
    """微服务基础客户端"""
    
    def __init__(
        self,
        base_url: str,
        jwt_auth: JWTAuth = None,
        timeout: int = 30,
        common_headers: dict = None
    ):
        self.http_client = HTTPClient(
            base_url=base_url,
            timeout=timeout,
            common_headers=common_headers
        )
        self.jwt_auth = jwt_auth
        
    def set_token(self, token: str):
        """设置 Token"""
        self.http_client.set_token(token)
        
    def login(self, username: str, password: str) -> str:
        """登录获取 Token（子类实现）"""
        raise NotImplementedError
        
    def ensure_token(self):
        """确保有 Token"""
        if not self.http_client.token:
            raise ValueError("Not logged in, please call login() first")
