"""HTTP 客户端封装"""
import requests
import uuid
import time
from typing import Dict, Optional, Any
from core.logger import get_logger


class HTTPClient:
    """HTTP 请求封装 - 支持微服务架构"""
    
    def __init__(
        self,
        base_url: str,
        timeout: int = 30,
        common_headers: Optional[Dict] = None
    ):
        self.base_url = base_url.rstrip('/')
        self.timeout = timeout
        self.session = requests.Session()
        self.logger = get_logger(__name__)
        
        # 默认 Headers
        self.default_headers = {
            "Content-Type": "application/json",
            "Accept": "application/json"
        }
        
        # 公共 Headers
        if common_headers:
            self.default_headers.update(common_headers)
        
        # 鉴权 Token
        self.token: Optional[str] = None
        
    def set_token(self, token: str):
        """设置鉴权 Token"""
        self.token = token
        
    def set_api_key(self, api_key: str):
        """设置 API Key（Basic Auth 用）"""
        self.api_key = api_key
        
    def _build_url(self, path: str) -> str:
        """构建完整 URL"""
        return f"{self.base_url}/{path.lstrip('/')}"
    
    def _get_headers(self, headers: Optional[Dict] = None) -> Dict:
        """合并 Headers"""
        merged = self.default_headers.copy()
        
        # 添加鉴权
        if self.token:
            merged["Authorization"] = f"Bearer {self.token}"
        
        # 合并自定义 Headers
        if headers:
            merged.update(headers)
            
        # 添加请求追踪 ID
        merged["X-Request-ID"] = merged.get("X-Request-ID", str(uuid.uuid4()))
        
        return merged
    
    def _log_request(
        self,
        method: str,
        url: str,
        params: Optional[Dict] = None,
        data: Optional[Dict] = None,
        json: Optional[Dict] = None,
        headers: Optional[Dict] = None
    ):
        """记录请求日志"""
        self.logger.info(f"=== REQUEST [{method}] ===")
        self.logger.info(f"URL: {url}")
        
        if headers:
            safe_headers = {k: v for k, v in headers.items() 
                           if k.lower() not in ['authorization', 'x-request-id']}
            if safe_headers:
                self.logger.info(f"Headers: {safe_headers}")
                
        if params:
            self.logger.info(f"Params: {params}")
        if json:
            self.logger.info(f"Body(JSON): {json}")
        if data:
            self.logger.info(f"Body(Data): {data}")
    
    def _log_response(self, resp: requests.Response):
        """记录响应日志"""
        self.logger.info(f"=== RESPONSE ===")
        self.logger.info(f"Status: {resp.status_code}")
        
        # 截断响应体
        body = resp.text[:500] if resp.text else ""
        if body:
            self.logger.info(f"Body: {body}")
    
    def request(
        self,
        method: str,
        path: str,
        params: Optional[Dict] = None,
        data: Optional[Dict] = None,
        json: Optional[Dict] = None,
        headers: Optional[Dict] = None,
        **kwargs
    ) -> requests.Response:
        """统一请求入口"""
        url = self._build_url(path)
        headers = self._get_headers(headers)
        
        # 记录请求
        self._log_request(method, url, params, data, json, headers)
        
        # 发送请求
        resp = self.session.request(
            method=method,
            url=url,
            params=params,
            data=data,
            json=json,
            headers=headers,
            timeout=self.timeout,
            **kwargs
        )
        
        # 记录响应
        self._log_response(resp)
        
        return resp
    
    def get(self, path: str, **kwargs) -> requests.Response:
        return self.request("GET", path, **kwargs)
    
    def post(self, path: str, **kwargs) -> requests.Response:
        return self.request("POST", path, **kwargs)
    
    def put(self, path: str, **kwargs) -> requests.Response:
        return self.request("PUT", path, **kwargs)
    
    def delete(self, path: str, **kwargs) -> requests.Response:
        return self.request("DELETE", path, **kwargs)
    
    def patch(self, path: str, **kwargs) -> requests.Response:
        return self.request("PATCH", path, **kwargs)
