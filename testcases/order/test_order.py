"""订单服务测试"""
import pytest
import allure


@allure.feature("订单服务")
@allure.story("订单创建")
class TestOrderCreate:
    """订单创建测试"""
    
    @allure.title("创建订单")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_order(self, user_client, order_client, cleanup_order):
        """测试创建订单"""
        # 获取当前用户
        user = user_client.get_current_user()
        user_id = user.get("id")
        
        order_data = {
            "user_id": user_id,
            "items": [
                {"product_id": "P001", "name": "商品1", "price": 100, "quantity": 2},
                {"product_id": "P002", "name": "商品2", "price": 50, "quantity": 1}
            ],
            "total_amount": 250,
            "remark": "测试订单"
        }
        
        with allure.step("创建订单"):
            result = order_client.create_order(order_data)
        
        with allure.step("验证订单创建"):
            assert result is not None
            assert "order_id" in result
            assert result.get("status") in ["pending", "created"]
        
        # 注册清理
        cleanup_order(result["order_id"])
    
    @allure.title("创建订单-参数为空")
    @allure.severity(allure.severity_level.NORMAL)
    def test_create_order_with_empty_params(self, order_client):
        """测试参数不完整创建订单失败"""
        order_data = {
            "user_id": ""
        }
        
        with allure.step("尝试创建订单"):
            with pytest.raises(Exception):
                order_client.create_order(order_data)


@allure.feature("订单服务")
@allure.story("订单查询")
class TestOrderQuery:
    """订单查询测试"""
    
    @allure.title("根据ID查询订单")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_get_order_by_id(self, user_client, order_client, cleanup_order):
        """测试根据ID查询订单"""
        # 先创建订单
        user = user_client.get_current_user()
        order_data = {
            "user_id": user.get("id"),
            "items": [{"product_id": "P001", "price": 100, "quantity": 1}],
            "total_amount": 100
        }
        created_order = order_client.create_order(order_data)
        order_id = created_order["order_id"]
        
        # 注册清理
        cleanup_order(order_id)
        
        with allure.step(f"查询订单 {order_id}"):
            order = order_client.get_order(order_id)
        
        with allure.step("验证查询结果"):
            assert order is not None
            assert order["order_id"] == order_id
    
    @allure.title("查询订单列表")
    @allure.severity(allure.severity_level.NORMAL)
    def test_list_orders(self, user_client, order_client):
        """测试查询订单列表"""
        user = user_client.get_current_user()
        
        with allure.step("查询当前用户订单列表"):
            orders = order_client.list_orders(user_id=user.get("id"))
        
        with allure.step("验证查询结果"):
            assert orders is not None
            assert isinstance(orders, list)


@allure.feature("订单服务")
@allure.story("订单支付")
class TestOrderPayment:
    """订单支付测试"""
    
    @allure.title("支付订单")
    @allure.severity(allure.severity_level.CRITICAL)
    @pytest.mark.skip(reason="需要真实支付渠道")
    def test_pay_order(self, user_client, order_client, payment_client, cleanup_order):
        """测试支付订单"""
        # 创建订单
        user = user_client.get_current_user()
        order_data = {
            "user_id": user.get("id"),
            "items": [{"product_id": "P001", "price": 100, "quantity": 1}],
            "total_amount": 100
        }
        order = order_client.create_order(order_data)
        order_id = order["order_id"]
        
        cleanup_order(order_id)
        
        with allure.step("支付订单"):
            pay_result = order_client.pay_order(order_id, payment_method="alipay")
        
        with allure.step("验证支付结果"):
            assert pay_result is not None
            assert "payment_id" in pay_result
    
    @allure.title("取消订单")
    @allure.severity(allure.severity_level.NORMAL)
    def test_cancel_order(self, user_client, order_client, cleanup_order):
        """测试取消订单"""
        # 创建订单
        user = user_client.get_current_user()
        order_data = {
            "user_id": user.get("id"),
            "items": [{"product_id": "P001", "price": 100, "quantity": 1}],
            "total_amount": 100
        }
        order = order_client.create_order(order_data)
        order_id = order["order_id"]
        
        # 不需要注册清理，因为已经取消
        
        with allure.step("取消订单"):
            result = order_client.cancel_order(order_id, reason="测试取消")
        
        with allure.step("验证取消结果"):
            assert result is True
