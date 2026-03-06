"""Thrift 客户端封装"""
import sys
from typing import Optional
from thrift import Thrift
from thrift.transport import TSocket, TTransport
from thrift.protocol import TBinaryProtocol
from core.logger import get_logger


logger = get_logger(__name__)


class ThriftClient:
    """Thrift 客户端封装"""
    
    def __init__(self, host: str, port: int, service_name: str = ""):
        self.host = host
        self.port = port
        self.service_name = service_name
        self.transport = None
        self.protocol = None
        self.client = None
        
    def connect(self):
        """建立连接"""
        self.transport = TSocket.TSocket(self.host, self.port)
        self.transport = TTransport.TBufferedTransport(self.transport)
        self.protocol = TBinaryProtocol.TBinaryProtocol(self.transport)
        self.transport.open()
        logger.info(f"Connected to {self.service_name} at {self.host}:{self.port}")
        return self
    
    def close(self):
        """关闭连接"""
        if self.transport:
            self.transport.close()
            logger.info(f"Disconnected from {self.service_name}")
    
    def __enter__(self):
        return self.connect()
    
    def __exit__(self, *args):
        self.close()
        
    def is_connected(self) -> bool:
        """检查是否连接"""
        return self.transport and self.transport.isOpen()
