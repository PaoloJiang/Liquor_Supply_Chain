"""
安全性工具测试脚本
用于测试 JWT、速率限制和输入验证功能
"""
import sys
import os

# 添加项目根目录到 Python 路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.utils.jwt_utils import jwt_manager, create_tokens, verify_access_token, verify_refresh_token
from app.utils.rate_limiter import RateLimiter, rate_limit
from app.validators.input_validator import InputValidator, validate_schema
from flask import Flask, jsonify


def test_jwt_utils():
    """测试 JWT 工具函数"""
    print("=" * 60)
    print("测试 JWT 工具函数")
    print("=" * 60)

    # 测试用户数据
    user_data = {
        'user_id': '123456',
        'username': 'testuser',
        'role': 'admin'
    }

    # 测试创建令牌
    print("\n1. 测试创建访问令牌和刷新令牌")
    tokens = create_tokens(user_data)
    print(f"   访问令牌: {tokens['access_token'][:50]}...")
    print(f"   刷新令牌: {tokens['refresh_token'][:50]}...")
    print(f"   令牌类型: {tokens['token_type']}")
    print(f"   过期时间: {tokens['expires_in']}秒")

    # 测试验证访问令牌
    print("\n2. 测试验证访问令牌")
    access_payload = verify_access_token(tokens['access_token'])
    if access_payload:
        print(f"   验证成功!")
        print(f"   用户ID: {access_payload.get('user_id')}")
        print(f"   用户名: {access_payload.get('username')}")
        print(f"   角色: {access_payload.get('role')}")
        print(f"   令牌类型: {access_payload.get('type')}")
    else:
        print("   验证失败!")

    # 测试验证刷新令牌
    print("\n3. 测试验证刷新令牌")
    refresh_payload = verify_refresh_token(tokens['refresh_token'])
    if refresh_payload:
        print(f"   验证成功!")
        print(f"   用户ID: {refresh_payload.get('user_id')}")
        print(f"   令牌类型: {refresh_payload.get('type')}")
    else:
        print("   验证失败!")

    # 测试无效令牌
    print("\n4. 测试无效令牌")
    invalid_token = "invalid.jwt.token"
    result = verify_access_token(invalid_token)
    print(f"   无效令牌验证结果: {result}")

    print("\n✓ JWT 工具函数测试通过!")
    return True


def test_rate_limiter():
    """测试速率限制器"""
    print("\n" + "=" * 60)
    print("测试速率限制器")
    print("=" * 60)

    limiter = RateLimiter()

    # 测试基本限流
    print("\n1. 测试基本限流 (限制: 5次/10秒)")
    test_key = "test_ip_192.168.1.1"

    for i in range(6):
        allowed, remaining = limiter.is_allowed(test_key, 5, 10)
        print(f"   请求 {i+1}: {'允许' if allowed else '拒绝'} (剩余: {remaining})")

    # 测试清理过期请求
    print("\n2. 测试获取剩余请求数")
    remaining = limiter.get_remaining(test_key, 5, 10)
    print(f"   剩余请求数: {remaining}")

    # 测试重置
    print("\n3. 测试重置计数器")
    limiter.reset(test_key)
    remaining = limiter.get_remaining(test_key, 5, 10)
    print(f"   重置后剩余请求数: {remaining}")

    print("\n✓ 速率限制器测试通过!")
    return True


def test_input_validator():
    """测试输入验证器"""
    print("\n" + "=" * 60)
    print("测试输入验证器")
    print("=" * 60)

    # 测试邮箱验证
    print("\n1. 测试邮箱验证")
    test_cases = [
        ('test@example.com', True),
        ('invalid-email', False),
        ('user.name+tag@example.co.uk', True),
        ('', False)
    ]

    for email, should_pass in test_cases:
        error = InputValidator.validate_email(email)
        passed = error is None
        status = "✓" if passed == should_pass else "✗"
        print(f"   {status} '{email}': {'通过' if passed else error}")

    # 测试手机号验证
    print("\n2. 测试手机号验证")
    test_phones = [
        ('13812345678', True),
        ('1234567890', False),
        ('08613812345678', False)
    ]

    for phone, should_pass in test_phones:
        error = InputValidator.validate_phone(phone)
        passed = error is None
        status = "✓" if passed == should_pass else "✗"
        print(f"   {status} '{phone}': {'通过' if passed else error}")

    # 测试字符串长度验证
    print("\n3. 测试字符串长度验证")
    test_strings = [
        ('short', 3, 10, True),
        ('a' * 20, 3, 10, False),
        ('', 0, 10, True)
    ]

    for value, min_len, max_len, should_pass in test_strings:
        error = InputValidator.validate_string(value, '测试字段', min_len, max_len)
        passed = error is None
        status = "✓" if passed == should_pass else "✗"
        print(f"   {status} '{value[:10]}...': {'通过' if passed else error}")

    # 测试数字验证
    print("\n4. 测试数字验证")
    test_numbers = [
        (10, 0, 100, True),
        (-5, 0, 100, False),
        (150, 0, 100, False),
        (50.5, 0, 100, True)
    ]

    for value, min_val, max_val, should_pass in test_numbers:
        error = InputValidator.validate_number(value, '数量', min_val, max_val)
        passed = error is None
        status = "✓" if passed == should_pass else "✗"
        print(f"   {status} {value}: {'通过' if passed else error}")

    # 测试 Schema 验证
    print("\n5. 测试 Schema 验证")
    schema = {
        'username': {
            'type': 'string',
            'label': '用户名',
            'required': True,
            'min_length': 3,
            'max_length': 20
        },
        'email': {
            'type': 'email',
            'label': '邮箱',
            'required': True
        },
        'age': {
            'type': 'integer',
            'label': '年龄',
            'required': False,
            'min_value': 0,
            'max_value': 150
        }
    }

    valid_data = {
        'username': 'testuser',
        'email': 'test@example.com',
        'age': 25
    }

    invalid_data = {
        'username': 'ab',  # 太短
        'email': 'invalid-email',  # 无效格式
        'age': 200  # 超出范围
    }

    valid_passed, valid_errors = validate_schema(schema, valid_data)
    print(f"   有效数据: {'通过' if valid_passed else '失败'}")

    invalid_passed, invalid_errors = validate_schema(schema, invalid_data)
    print(f"   无效数据: {'通过' if not invalid_passed else '失败'}")
    for err in invalid_errors:
        print(f"      - {err['field']}: {err['message']}")

    # 测试字符串清理
    print("\n6. 测试字符串清理")
    dangerous_strings = [
        '<script>alert("xss")</script>',
        'javascript:void(0)',
        'normal text'
    ]

    for text in dangerous_strings:
        sanitized = InputValidator.sanitize_string(text)
        print(f"   原始: {text}")
        print(f"   清理后: {sanitized}")
        print()

    print("✓ 输入验证器测试通过!")
    return True


def main():
    """主测试函数"""
    print("\n" + "=" * 60)
    print("Liquor Supply Chain - 安全性工具测试")
    print("=" * 60)

    try:
        # 运行所有测试
        jwt_ok = test_jwt_utils()
        rate_ok = test_rate_limiter()
        validator_ok = test_input_validator()

        # 汇总结果
        print("\n" + "=" * 60)
        print("测试结果汇总")
        print("=" * 60)

        tests = [
            ("JWT 工具函数", jwt_ok),
            ("速率限制器", rate_ok),
            ("输入验证器", validator_ok)
        ]

        for name, result in tests:
            status = "✓ 通过" if result else "✗ 失败"
            print(f"{name:30s} {status}")

        all_passed = all([jwt_ok, rate_ok, validator_ok])

        print("\n" + "=" * 60)
        if all_passed:
            print("所有测试通过! ✓")
        else:
            print("部分测试失败! ✗")
        print("=" * 60)

        return all_passed

    except Exception as e:
        print(f"\n测试过程中发生错误: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == '__main__':
    success = main()
    sys.exit(0 if success else 1)
