"""JWT 鉴权模块"""
import jwt
import time
import base64
import hashlib
import hmac
from typing import Dict, Optional
from core.logger import get_logger


logger = get_logger(__name__)


class JWTAuth:
    """JWT 鉴权管理"""
    
    def __init__(self, secret_key: str, algorithm: str = "HS256"):
        self.secret_key = secret_key
        self.algorithm = algorithm
        self.token: Optional[str] = None
        
    def create_token(
        self,
        user_id: str,
        username: str,
        role: str = "user",
        expires_in: int = 7200
    ) -> str:
        """创建 JWT Token"""
        payload = {
            "sub": user_id,
            "username": username,
            "role": role,
            "iat": int(time.time()),
            "exp": int(time.time()) + expires_in
        }
        
        token = jwt.encode(
            payload,
            self.secret_key,
            algorithm=self.algorithm
        )
        
        logger.info(f"Created JWT token for user: {username}")
        return token
    
    def verify_token(self, token: str) -> Dict:
        """验证 JWT Token"""
        try:
            payload = jwt.decode(
                token,
                self.secret_key,
                algorithms=[self.algorithm]
            )
            return {"valid": True, "payload": payload}
        except jwt.ExpiredSignatureError:
            return {"valid": False, "error": "Token expired"}
        except jwt.InvalidTokenError as e:
            return {"valid": False, "error": str(e)}
    
    def get_auth_headers(self, token: str = None) -> Dict[str, str]:
        """获取鉴权 Header"""
        if token is None:
            token = self.token
            
        if token:
            return {"Authorization": f"Bearer {token}"}
        return {}
    
    def set_token(self, token: str):
        """设置 Token"""
        self.token = token


class APISigner:
    """API 签名"""
    
    def __init__(self, secret_key: str):
        self.secret_key = secret_key
        
    def sign(self, params: Dict, sign_type: str = "MD5") -> str:
        """生成签名
        
        签名规则:
        1. 按参数名排序
        2. 拼接成 key1=value1&key2=value2
        3. 末尾拼接密钥
        4. 计算签名
        """
        # 排序
        sorted_params = sorted(params.items())
        
        # 拼接
        sign_str = "&".join([f"{k}={v}" for k, v in sorted_params])
        sign_str += f"&secret={self.secret_key}"
        
        # 计算签名
        if sign_type == "MD5":
            sign = hashlib.md5(sign_str.encode()).hexdigest()
        elif sign_type == "SHA256":
            sign = hashlib.sha256(sign_str.encode()).hexdigest()
        else:
            raise ValueError(f"Unsupported sign type: {sign_type}")
        
        logger.debug(f"Generated signature: {sign}")
        return sign
    
    def verify(self, params: Dict, sign: str, sign_type: str = "MD5") -> bool:
        """验证签名"""
        calculated_sign = self.sign(params, sign_type)
        return calculated_sign == sign


class BasicAuth:
    """Basic Auth 鉴权"""
    
    @staticmethod
    def encode(username: str, password: str) -> str:
        """生成 Basic Auth 字符串"""
        credentials = f"{username}:{password}"
        encoded = base64.b64encode(credentials.encode()).decode()
        return f"Basic {encoded}"
    
    @staticmethod
    def get_headers(username: str, password: str) -> Dict[str, str]:
        """获取 Basic Auth Header"""
        return {"Authorization": BasicAuth.encode(username, password)}
