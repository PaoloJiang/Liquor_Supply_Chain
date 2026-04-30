"""
输入验证器
提供全面的输入验证功能
"""
import re
from typing import Any, Dict, List, Optional, Callable
from datetime import datetime
from bson import ObjectId


class ValidationError(Exception):
    """验证错误异常"""
    def __init__(self, errors: List[Dict[str, Any]]):
        self.errors = errors
        super().__init__(str(errors))


class InputValidator:
    """输入验证器"""

    # 预定义的正则表达式
    PATTERNS = {
        'email': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
        'phone': r'^1[3-9]\d{9}$',
        'username': r'^[a-zA-Z0-9_]{3,20}$',
        'password': r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)[a-zA-Z\d@$!%*?&]{8,}$',
        'url': r'^https?://[^\s/$.?#].[^\s]*$',
        'ip': r'^(\d{1,3}\.){3}\d{1,3}$',
        'postcode': r'^\d{6}$',
        'id_card': r'^\d{17}[\dXx]$'
    }

    # 长度限制
    MAX_STRING_LENGTH = 1000
    MAX_ARRAY_LENGTH = 100
    MAX_OBJECT_DEPTH = 5

    @staticmethod
    def validate_string(value: Any, field_name: str,
                       min_length: int = 0, max_length: int = None,
                       pattern: str = None, required: bool = False) -> Optional[str]:
        """
        验证字符串

        Returns:
            错误消息，如果验证通过返回 None
        """
        if value is None or value == '':
            if required:
                return f"{field_name}不能为空"
            return None

        if not isinstance(value, str):
            return f"{field_name}必须是字符串"

        if len(value) < min_length:
            return f"{field_name}长度不能少于{min_length}个字符"

        max_len = max_length or InputValidator.MAX_STRING_LENGTH
        if len(value) > max_len:
            return f"{field_name}长度不能超过{max_len}个字符"

        if pattern:
            if not re.match(pattern, value):
                return f"{field_name}格式不正确"

        return None

    @staticmethod
    def validate_email(value: Any, field_name: str = '邮箱', required: bool = True) -> Optional[str]:
        """验证邮箱"""
        error = InputValidator.validate_string(value, field_name, required=required)
        if error:
            return error

        if value and not re.match(InputValidator.PATTERNS['email'], value):
            return f"{field_name}格式不正确"

        return None

    @staticmethod
    def validate_phone(value: Any, field_name: str = '手机号', required: bool = False) -> Optional[str]:
        """验证手机号"""
        error = InputValidator.validate_string(value, field_name, required=required)
        if error:
            return error

        if value and not re.match(InputValidator.PATTERNS['phone'], value):
            return f"{field_name}格式不正确"

        return None

    @staticmethod
    def validate_number(value: Any, field_name: str,
                       min_value: float = None, max_value: float = None,
                       required: bool = False) -> Optional[str]:
        """验证数字"""
        if value is None:
            if required:
                return f"{field_name}不能为空"
            return None

        try:
            num = float(value)
        except (TypeError, ValueError):
            return f"{field_name}必须是数字"

        if min_value is not None and num < min_value:
            return f"{field_name}不能小于{min_value}"

        if max_value is not None and num > max_value:
            return f"{field_name}不能大于{max_value}"

        return None

    @staticmethod
    def validate_integer(value: Any, field_name: str,
                       min_value: int = None, max_value: int = None,
                       required: bool = False) -> Optional[str]:
        """验证整数"""
        error = InputValidator.validate_number(value, field_name, min_value, max_value, required)
        if error:
            return error

        if value is not None and not float(value).is_integer():
            return f"{field_name}必须是整数"

        return None

    @staticmethod
    def validate_boolean(value: Any, field_name: str, required: bool = False) -> Optional[str]:
        """验证布尔值"""
        if value is None:
            if required:
                return f"{field_name}不能为空"
            return None

        if not isinstance(value, bool):
            return f"{field_name}必须是布尔值"

        return None

    @staticmethod
    def validate_array(value: Any, field_name: str,
                     min_length: int = 0, max_length: int = None,
                     item_validator: Callable = None,
                     required: bool = False) -> Optional[str]:
        """验证数组"""
        if value is None:
            if required:
                return f"{field_name}不能为空"
            return None

        if not isinstance(value, list):
            return f"{field_name}必须是数组"

        max_len = max_length or InputValidator.MAX_ARRAY_LENGTH
        if len(value) < min_length:
            return f"{field_name}长度不能少于{min_length}个元素"

        if len(value) > max_len:
            return f"{field_name}长度不能超过{max_len}个元素"

        # 验证每个元素
        if item_validator:
            for i, item in enumerate(value):
                error = item_validator(item, f"{field_name}[{i}]")
                if error:
                    return error

        return None

    @staticmethod
    def validate_object_id(value: Any, field_name: str = 'ID', required: bool = True) -> Optional[str]:
        """验证 MongoDB ObjectId"""
        if value is None:
            if required:
                return f"{field_name}不能为空"
            return None

        if isinstance(value, ObjectId):
            return None

        if isinstance(value, str):
            if ObjectId.is_valid(value):
                return None
            return f"{field_name}格式不正确"

        return f"{field_name}必须是有效的ObjectId"

    @staticmethod
    def validate_enum(value: Any, field_name: str, allowed_values: List[Any],
                     required: bool = False) -> Optional[str]:
        """验证枚举值"""
        if value is None:
            if required:
                return f"{field_name}不能为空"
            return None

        if value not in allowed_values:
            return f"{field_name}必须是以下值之一: {', '.join(map(str, allowed_values))}"

        return None

    @staticmethod
    def validate_date(value: Any, field_name: str, required: bool = False) -> Optional[str]:
        """验证日期"""
        if value is None:
            if required:
                return f"{field_name}不能为空"
            return None

        if isinstance(value, datetime):
            return None

        if isinstance(value, str):
            try:
                datetime.fromisoformat(value.replace('Z', '+00:00'))
                return None
            except ValueError:
                return f"{field_name}日期格式不正确"

        return f"{field_name}必须是有效的日期"

    @staticmethod
    def validate_object(value: Any, field_name: str,
                       schema: Dict[str, Callable],
                       required: bool = False,
                       allow_extra: bool = False) -> Optional[str]:
        """验证对象（基于 schema）"""
        if value is None:
            if required:
                return f"{field_name}不能为空"
            return None

        if not isinstance(value, dict):
            return f"{field_name}必须是对象"

        errors = []

        # 验证必需字段
        for field, validator in schema.items():
            if field in value:
                error = validator(value[field], field)
                if error:
                    errors.append(error)
            elif callable(getattr(validator, '__self__', None)):
                # 如果 validator 是静态方法，检查其 required 属性
                pass

        # 检查额外字段
        if not allow_extra:
            allowed_fields = set(schema.keys())
            extra_fields = set(value.keys()) - allowed_fields
            if extra_fields:
                return f"{field_name}包含不允许的字段: {', '.join(extra_fields)}"

        if errors:
            return errors[0]

        return None

    @staticmethod
    def sanitize_string(value: str) -> str:
        """
        清理字符串，移除潜在的危险字符

        注意：此方法会移除 HTML 标签和特殊字符
        """
        if not value:
            return value

        # 移除 HTML 标签
        value = re.sub(r'<[^>]*>', '', value)

        # 移除控制字符
        value = re.sub(r'[\x00-\x1f\x7f-\x9f]', '', value)

        # 移除潜在的危险模式
        dangerous_patterns = [
            r'javascript:',
            r'on\w+\s*=',
            r'<script',
            r'</script',
        ]

        for pattern in dangerous_patterns:
            value = re.sub(pattern, '', value, flags=re.IGNORECASE)

        return value.strip()


def validate_schema(schema: Dict[str, Dict], data: Dict) -> tuple[bool, List[Dict]]:
    """
    根据 schema 验证数据

    Args:
        schema: 验证规则字典，格式: {field_name: {'type': 'string', 'required': True, ...}}
        data: 待验证的数据字典

    Returns:
        (是否通过, 错误列表)
    """
    errors = []

    for field_name, rules in schema.items():
        value = data.get(field_name)
        field_label = rules.get('label', field_name)

        # 检查必需
        if rules.get('required', False) and value is None:
            errors.append({
                'field': field_name,
                'message': f"{field_label}不能为空"
            })
            continue

        # 如果值不存在且不是必需的，跳过其他验证
        if value is None:
            continue

        # 类型验证
        field_type = rules.get('type')

        validators = {
            'string': InputValidator.validate_string,
            'email': InputValidator.validate_email,
            'phone': InputValidator.validate_phone,
            'number': InputValidator.validate_number,
            'integer': InputValidator.validate_integer,
            'boolean': InputValidator.validate_boolean,
            'array': InputValidator.validate_array,
            'object_id': InputValidator.validate_object_id,
            'date': InputValidator.validate_date,
            'enum': lambda v, f, **kw: InputValidator.validate_enum(v, f, rules.get('allowed_values', []), **kw)
        }

        validator = validators.get(field_type)
        if validator:
            validator_kwargs = {k: v for k, v in rules.items()
                               if k not in ['type', 'label', 'required']}

            error = validator(value, field_label, **validator_kwargs)
            if error:
                errors.append({
                    'field': field_name,
                    'message': error
                })

    return len(errors) == 0, errors
