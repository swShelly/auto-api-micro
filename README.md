# 微服务接口自动化测试项目

## 项目结构

```
auto-api-micro/
├── config/
│   ├── config.yaml        # 环境配置
│   └── services.yaml      # 微服务配置
├── core/
│   ├── http_client.py    # 基础 HTTP 封装
│   ├── auth.py           # JWT/OAuth 鉴权
│   ├── logger.py         # 日志
│   └── signer.py         # 接口签名
├── clients/
│   ├── base_client.py    # 基础客户端
│   ├── user_client.py    # 用户服务
│   ├── order_client.py   # 订单服务
│   └── payment_client.py # 支付服务
├── fixtures/
│   └── __init__.py       # Pytest Fixtures
├── testcases/
│   ├── user/             # 用户服务测试
│   ├── order/            # 订单服务测试
│   └── payment/         # 支付服务测试
├── conftest.py           # Pytest 配置
└── pytest.ini            # Pytest 配置文件
```

## 快速开始

```bash
# 安装依赖
pip install -r requirements.txt

# 运行所有测试
pytest

# 运行指定服务测试
pytest testcases/user/
pytest testcases/order/

# 生成报告
pytest --alluredir=reports/allure
allure serve reports/allure
```

## 环境

- dev: 开发环境
- staging: 预发布环境
- prod: 生产环境

切换环境：`pytest --env=staging`
