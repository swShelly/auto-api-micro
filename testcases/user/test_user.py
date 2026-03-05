"""用户服务测试"""
import pytest
import allure


@allure.feature("用户服务")
@allure.story("用户登录")
class TestUserLogin:
    """用户登录测试"""
    
    @allure.title("正常登录")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_login_success(self, user_client, test_accounts):
        """测试正常登录"""
        account = test_accounts.get("user_service", {})
        
        with allure.step("执行登录"):
            token = user_client.login(
                username=account.get("username"),
                password=account.get("password")
            )
        
        with allure.step("验证登录结果"):
            assert token is not None
            assert user_client.http_client.token == token
    
    @allure.title("密码错误登录失败")
    @allure.severity(allure.severity_level.NORMAL)
    def test_login_wrong_password(self, user_client):
        """测试密码错误"""
        with allure.step("使用错误密码登录"):
            with pytest.raises(Exception):
                user_client.login(
                    username="test_user",
                    password="wrong_password"
                )


@allure.feature("用户服务")
@allure.story("用户信息")
class TestUserInfo:
    """用户信息测试"""
    
    @allure.title("获取当前用户信息")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_get_current_user(self, user_client):
        """获取当前登录用户信息"""
        with allure.step("获取用户信息"):
            user_info = user_client.get_current_user()
        
        with allure.step("验证用户信息"):
            assert user_info is not None
            assert "id" in user_info
            assert "username" in user_info
    
    @allure.title("根据ID获取用户信息")
    @allure.severity(allure.severity_level.NORMAL)
    def test_get_user_by_id(self, user_client):
        """根据用户ID获取信息"""
        # 先获取当前用户
        current_user = user_client.get_current_user()
        user_id = current_user.get("id")
        
        with allure.step(f"获取用户 {user_id} 的信息"):
            user_info = user_client.get_user_info(user_id)
        
        with allure.step("验证用户信息"):
            assert user_info["id"] == user_id


@allure.feature("用户服务")
@allure.story("用户CRUD")
class TestUserCRUD:
    """用户CRUD测试"""
    
    @allure.title("创建用户")
    @allure.severity(allure.severity_level.CRITICAL)
    def test_create_user(self, user_client, cleanup_user):
        """测试创建用户"""
        user_data = {
            "username": f"test_user_{int(pytest.timestamp)}",
            "email": f"test_{pytest.timestamp}@example.com",
            "password": "Test@123456",
            "nickname": "测试用户"
        }
        
        with allure.step("创建用户"):
            result = user_client.create_user(user_data)
        
        with allure.step("验证创建结果"):
            assert result is not None
            assert "id" in result
            assert result.get("username") == user_data["username"]
        
        # 注册清理
        cleanup_user(result["id"])
    
    @allure.title("更新用户信息")
    @allure.severity(allure.severity_level.NORMAL)
    def test_update_user(self, user_client):
        """测试更新用户"""
        # 先获取当前用户
        current_user = user_client.get_current_user()
        user_id = current_user.get("id")
        
        update_data = {
            "nickname": "新昵称"
        }
        
        with allure.step("更新用户信息"):
            result = user_client.update_user(user_id, update_data)
        
        with allure.step("验证更新结果"):
            assert result.get("nickname") == update_data["nickname"]


# 时间戳 fixture
@pytest.fixture
def timestamp():
    import time
    return int(time.time() * 1000)
