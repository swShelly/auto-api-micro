"""Pytest 配置和 Fixtures"""
import pytest
import yaml
import os
from pathlib import Path
from typing import Dict

# 导入核心模块
from core.http_client import HTTPClient
from core.auth import JWTAuth
from clients.user_client import UserClient
from clients.order_client import OrderClient
from clients.payment_client import PaymentClient
from core.thrift_client import ThriftClient


# ========== 配置加载 ==========

PROJECT_ROOT = Path(__file__).parent
CONFIG_PATH = PROJECT_ROOT / "config" / "config.yaml"


def load_config() -> dict:
    """加载配置文件"""
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_services_config() -> dict:
    """加载服务配置"""
    services_path = PROJECT_ROOT / "config" / "services.yaml"
    with open(services_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


def load_thrift_config() -> dict:
    """加载 Thrift 配置"""
    thrift_path = PROJECT_ROOT / "config" / "thrift.yaml"
    with open(thrift_path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f)


# ========== 命令行选项 ==========

def pytest_addoption(parser):
    """添加命令行选项"""
    parser.addoption(
        "--env",
        action="store",
        default="dev",
        help="选择环境: dev/staging/prod"
    )


# ========== 核心 Fixtures ==========

@pytest.fixture(scope="session")
def env_name(request):
    """环境名称"""
    return request.config.getoption("--env")


@pytest.fixture(scope="session")
def config(env_name):
    """全局配置"""
    cfg = load_config()
    cfg["current_env"] = env_name
    
    # 加载当前环境配置
    env_cfg = cfg["env"].get(env_name, cfg["env"]["dev"])
    cfg["gateway_url"] = env_cfg.get("gateway_url", cfg["gateway_url"])
    cfg["services"] = env_cfg.get("services", {})
    cfg["auth"] = env_cfg.get("auth", {})
    
    return cfg


@pytest.fixture(scope="session")
def services_config():
    """服务配置"""
    return load_services_config()


@pytest.fixture(scope="session")
def thrift_config():
    """Thrift 配置"""
    return load_thrift_config()


@pytest.fixture(scope="session")
def common_headers(services_config):
    """公共 Headers"""
    return services_config.get("common_headers", {})


# ========== 鉴权 Fixtures ==========

@pytest.fixture(scope="session")
def jwt_auth(config):
    """JWT 鉴权"""
    jwt_secret = config["auth"].get("jwt_secret", "default_secret")
    return JWTAuth(secret_key=jwt_secret)


@pytest.fixture(scope="session")
def test_accounts(config):
    """测试账号配置"""
    return config.get("test_accounts", {})


# ========== 服务客户端 Fixtures ==========

@pytest.fixture(scope="session")
def user_service_config(config, services_config):
    """用户服务配置"""
    svc = services_config.get("user_service", {})
    base_url = config["services"].get("user_service", "http://localhost:8001")
    return {
        "base_url": base_url,
        "timeout": svc.get("timeout", 30),
        "auth_type": svc.get("auth_type", "jwt")
    }


@pytest.fixture(scope="session")
def user_client(config, jwt_auth, user_service_config, common_headers):
    """用户服务客户端"""
    client = UserClient(
        base_url=user_service_config["base_url"],
        jwt_auth=jwt_auth,
        timeout=user_service_config["timeout"],
        common_headers=common_headers
    )
    
    # 自动登录
    accounts = config.get("test_accounts", {}).get("user_service", {})
    if accounts:
        client.login(
            username=accounts.get("username"),
            password=accounts.get("password")
        )
    
    return client


@pytest.fixture(scope="session")
def order_service_config(config, services_config):
    """订单服务配置"""
    svc = services_config.get("order_service", {})
    base_url = config["services"].get("order_service", "http://localhost:8002")
    return {
        "base_url": base_url,
        "timeout": svc.get("timeout", 30),
        "auth_type": svc.get("auth_type", "jwt")
    }


@pytest.fixture(scope="session")
def order_client(config, jwt_auth, order_service_config, common_headers, user_client):
    """订单服务客户端
    
    注意：订单服务复用用户服务的 token
    """
    client = OrderClient(
        base_url=order_service_config["base_url"],
        jwt_auth=jwt_auth,
        timeout=order_service_config["timeout"],
        common_headers=common_headers
    )
    
    # 复用用户服务的 token
    if user_client.http_client.token:
        client.set_token(user_client.http_client.token)
    
    return client


@pytest.fixture(scope="session")
def payment_service_config(config, services_config):
    """支付服务配置"""
    svc = services_config.get("payment_service", {})
    base_url = config["services"].get("payment_service", "http://localhost:8003")
    return {
        "base_url": base_url,
        "timeout": svc.get("timeout", 30),
        "auth_type": svc.get("auth_type", "jwt")
    }


@pytest.fixture(scope="session")
def payment_client(config, jwt_auth, payment_service_config, common_headers, user_client):
    """支付服务客户端
    
    注意：支付服务复用用户服务的 token
    """
    client = PaymentClient(
        base_url=payment_service_config["base_url"],
        jwt_auth=jwt_auth,
        timeout=payment_service_config["timeout"],
        common_headers=common_headers
    )
    
    # 复用用户服务的 token
    if user_client.http_client.token:
        client.set_token(user_client.http_client.token)
    
    return client


# ========== 数据清理 Fixtures ==========

@pytest.fixture
def cleanup_user(user_client):
    """清理用户数据"""
    created_users = []
    
    def register(user_id: str):
        created_users.append(user_id)
        
    yield register
    
    # 清理
    for user_id in created_users:
        try:
            user_client.delete_user(user_id)
        except Exception:
            pass


@pytest.fixture
def cleanup_order(order_client):
    """清理订单数据"""
    created_orders = []
    
    def register(order_id: str):
        created_orders.append(order_id)
        
    yield register
    
    # 清理
    for order_id in created_orders:
        try:
            order_client.cancel_order(order_id)
        except Exception:
            pass


# ========== Thrift 客户端 Fixtures ==========

@pytest.fixture(scope="session")
def thrift_user_service_config(thrift_config):
    """用户 Thrift 服务配置"""
    svc = thrift_config.get("thrift_services", {}).get("user_service", {})
    return {
        "host": svc.get("host", "localhost"),
        "port": svc.get("port", 9090),
        "thrift_file": svc.get("thrift_file", "thrift/user.thrift")
    }


@pytest.fixture(scope="session")
def user_thrift_client(thrift_user_service_config):
    """用户服务 Thrift 客户端
    
    注意：需要在 gen-py 目录下有生成的 Thrift 代码
    """
    # 动态导入（需要先运行 thrift 编译命令）
    try:
        from clients.thrift_user_client import UserThriftClient
        
        client = UserThriftClient(
            host=thrift_user_service_config["host"],
            port=thrift_user_service_config["port"]
        )
        client.connect()
        yield client
        client.close()
        
    except ImportError as e:
        pytest.skip(f"Thrift 客户端未配置: {e}")
    except Exception as e:
        pytest.skip(f"无法连接 Thrift 服务: {e}")
