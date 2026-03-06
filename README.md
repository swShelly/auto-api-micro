# 微服务接口自动化测试项目

## 项目结构

```
auto-api-micro/
├── config/
│   ├── config.yaml        # 环境配置
│   ├── services.yaml      # 微服务配置
│   └── thrift.yaml       # Thrift 服务配置
├── core/
│   ├── http_client.py    # HTTP 客户端
│   ├── thrift_client.py # Thrift 客户端
│   ├── auth.py           # JWT/OAuth/鉴权
│   ├── logger.py         # 日志
│   └── signer.py         # 接口签名
├── clients/
│   ├── base_client.py       # 基础客户端
│   ├── user_client.py       # 用户服务 (HTTP)
│   ├── order_client.py     # 订单服务 (HTTP)
│   ├── payment_client.py   # 支付服务 (HTTP)
│   └── thrift_user_client.py  # 用户服务 (Thrift)
├── thrift/
│   └── README.md        # Thrift 定义文件说明
├── fixtures/
│   └── __init__.py       # Pytest Fixtures
├── testcases/
│   ├── user/             # 用户服务测试
│   ├── order/            # 订单服务测试
│   ├── payment/          # 支付服务测试
│   └── thrift/          # Thrift 测试
├── conftest.py           # Pytest 配置
└── pytest.ini            # Pytest 配置文件
```

---

## Thrift 支持

### 1. 安装依赖

```bash
pip install thrift
```

### 2. 配置 Thrift 服务

编辑 `config/thrift.yaml`:

```yaml
thrift_services:
  user_service:
    host: "localhost"
    port: 9090
    thrift_file: "thrift/user.thrift"
```

### 3. 编译 Thrift 文件

```bash
# 编译 Thrift 定义文件
thrift -r --gen py thrift/user.thrift

# 将生成代码移到 gen-py 目录
mv gen-py/* gen-py/
```

### 4. 运行 Thrift 测试

```bash
# 运行 Thrift 测试
pytest testcases/thrift/

# 运行所有测试
pytest
```

---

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
