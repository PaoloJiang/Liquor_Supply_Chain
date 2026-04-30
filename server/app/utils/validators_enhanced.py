"""
增强的输入验证模块
提供全面的输入验证和清理功能
"""
import re
from typing import Optional, List, Dict, Tuple, Any
from decimal import Decimal, InvalidOperation
from datetime import datetime
import html


class ValidationError(Exception):
    """验证错误异常"""
    
    def __init__(self, field: str, message: str):
        self.field = field
        self.message = message
        super().__init__(f"{field}: {message}")


class ValidationResult:
    """验证结果"""
    
    def __init__(self):
        self.errors: List[Dict[str, str]] = []
        self.passed = True
    
    def add_error(self, field: str, message: str):
        self.errors.append({'field': field, 'message': message})
        self.passed = False
    
    def is_valid(self) -> bool:
        return self.passed
    
    def get_errors(self) -> List[Dict[str, str]]:
        return self.errors


class InputValidator:
    """
    输入验证器
    提供各类输入的验证和清理功能
    """
    
    # 安全字符串模式（允许中文、英文、数字、部分符号）
    SAFE_STRING_PATTERN = re.compile(r'^[\w\s\u4e00-\u9fa5\-\_\.\,\;\:\!\?\+\=\(\)\[\]\{\}\/\\]+$')
    
    # 邮箱模式
    EMAIL_PATTERN = re.compile(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$')
    
    # 手机号模式（中国大陆）
    PHONE_PATTERN = re.compile(r'^1[3-9]\d{9}$')
    
    # 仓库ID模式
    WAREHOUSE_ID_PATTERN = re.compile(r'^WH-\d{3,}$')
    
    # 最大长度限制
    MAX_LENGTHS = {
        'username': 50,
        'password': 128,
        'email': 100,
        'product_code': 20,
        'product_name': 200,
        'description': 1000,
        'remarks': 500,
        'name': 100,
        'address': 300,
        'phone': 20,
        'company_name': 200
    }
    
    # 数量范围限制
    QUANTITY_MIN = Decimal('0.01')
    QUANTITY_MAX = Decimal('1000000')
    
    # 价格范围限制
    PRICE_MIN = Decimal('0.01')
    PRICE_MAX = Decimal('10000000')
    
    @classmethod
    def validate_string(
        cls,
        value: Any,
        field_name: str,
        required: bool = False,
        min_length: int = 0,
        max_length: int = None,
        pattern: Optional[str] = None,
        pattern_message: Optional[str] = None
    ) -> ValidationResult:
        """验证字符串"""
        result = ValidationResult()
        
        if value is None or value == '':
            if required:
                result.add_error(field_name, f'{field_name}不能为空')
            return result
        
        if not isinstance(value, str):
            result.add_error(field_name, f'{field_name}必须是字符串')
            return result
        
        value = value.strip()
        
        if len(value) < min_length:
            result.add_error(field_name, f'{field_name}长度不能少于{min_length}个字符')
        
        if max_length and len(value) > max_length:
            result.add_error(field_name, f'{field_name}长度不能超过{max_length}个字符')
        
        if pattern and not pattern.match(value):
            message = pattern_message or f'{field_name}格式不正确'
            result.add_error(field_name, message)
        
        return result
    
    @classmethod
    def validate_email(cls, email: str, field_name: str = '邮箱', required: bool = True) -> ValidationResult:
        """验证邮箱"""
        result = ValidationResult()
        
        if not email:
            if required:
                result.add_error(field_name, f'{field_name}不能为空')
            return result
        
        email = email.strip().lower()
        
        if not cls.EMAIL_PATTERN.match(email):
            result.add_error(field_name, f'{field_name}格式不正确')
        
        if len(email) > cls.MAX_LENGTHS.get('email', 100):
            result.add_error(field_name, f'{field_name}长度超出限制')
        
        return result
    
    @classmethod
    def validate_phone(cls, phone: str, field_name: str = '手机号', required: bool = False) -> ValidationResult:
        """验证手机号"""
        result = ValidationResult()
        
        if not phone:
            if required:
                result.add_error(field_name, f'{field_name}不能为空')
            return result
        
        phone = phone.strip()
        
        if not cls.PHONE_PATTERN.match(phone):
            result.add_error(field_name, f'{field_name}格式不正确（应为11位手机号）')
        
        return result
    
    @classmethod
    def validate_quantity(
        cls,
        quantity: Any,
        field_name: str = '数量',
        required: bool = True,
        min_value: Optional[Decimal] = None,
        max_value: Optional[Decimal] = None
    ) -> ValidationResult:
        """验证数量"""
        result = ValidationResult()
        
        if quantity is None:
            if required:
                result.add_error(field_name, f'{field_name}不能为空')
            return result
        
        try:
            qty = Decimal(str(quantity))
        except (InvalidOperation, ValueError, TypeError):
            result.add_error(field_name, f'{field_name}必须是有效的数字')
            return result
        
        if qty < 0:
            result.add_error(field_name, f'{field_name}不能为负数')
            return result
        
        if required and qty == 0:
            result.add_error(field_name, f'{field_name}必须大于0')
        
        min_allowed = min_value or cls.QUANTITY_MIN
        if qty < min_allowed:
            result.add_error(field_name, f'{field_name}不能小于{min_allowed}')
        
        max_allowed = max_value or cls.QUANTITY_MAX
        if qty > max_allowed:
            result.add_error(field_name, f'{field_name}超出合理范围（最大{max_allowed}）')
        
        return result
    
    @classmethod
    def validate_price(
        cls,
        price: Any,
        field_name: str = '价格',
        required: bool = True,
        min_value: Optional[Decimal] = None,
        max_value: Optional[Decimal] = None
    ) -> ValidationResult:
        """验证价格"""
        result = ValidationResult()
        
        if price is None:
            if required:
                result.add_error(field_name, f'{field_name}不能为空')
            return result
        
        try:
            p = Decimal(str(price))
        except (InvalidOperation, ValueError, TypeError):
            result.add_error(field_name, f'{field_name}必须是有效的数字')
            return result
        
        if p < 0:
            result.add_error(field_name, f'{field_name}不能为负数')
        
        min_allowed = min_value or cls.PRICE_MIN
        if p < min_allowed and required:
            result.add_error(field_name, f'{field_name}必须大于{min_allowed}')
        
        max_allowed = max_value or cls.PRICE_MAX
        if p > max_allowed:
            result.add_error(field_name, f'{field_name}超出合理范围（最大{max_allowed}）')
        
        return result
    
    @classmethod
    def validate_product_code(cls, code: str, required: bool = True) -> ValidationResult:
        """验证商品编码"""
        result = ValidationResult()
        
        if not code:
            if required:
                result.add_error('product_code', '商品编码不能为空')
            return result
        
        code = code.strip().upper()
        
        if not re.match(r'^[A-Z0-9\-]+$', code):
            result.add_error('product_code', '商品编码只能包含字母、数字和连字符')
        
        if len(code) > cls.MAX_LENGTHS['product_code']:
            result.add_error('product_code', f"商品编码长度不能超过{cls.MAX_LENGTHS['product_code']}")
        
        return result
    
    @classmethod
    def validate_warehouse_id(cls, warehouse_id: str, required: bool = True) -> ValidationResult:
        """验证仓库ID"""
        result = ValidationResult()
        
        if not warehouse_id:
            if required:
                result.add_error('warehouse_id', '仓库ID不能为空')
            return result
        
        warehouse_id = warehouse_id.strip()
        
        if len(warehouse_id) > 50:
            result.add_error('warehouse_id', '仓库ID长度超出限制')
        
        if not re.match(r'^[\w\-]+$', warehouse_id):
            result.add_error('warehouse_id', '仓库ID格式不正确')
        
        return result
    
    @classmethod
    def validate_date_range(
        cls,
        start_date: Any,
        end_date: Any,
        field_name: str = '日期范围'
    ) -> ValidationResult:
        """验证日期范围"""
        result = ValidationResult()
        
        if start_date and end_date:
            try:
                if isinstance(start_date, str):
                    start = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
                else:
                    start = start_date
                
                if isinstance(end_date, str):
                    end = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
                else:
                    end = end_date
                
                if start > end:
                    result.add_error(field_name, '开始日期不能晚于结束日期')
                
                delta = end - start
                if delta.days > 365:
                    result.add_error(field_name, '日期范围不能超过365天')
                    
            except (ValueError, TypeError) as e:
                result.add_error(field_name, f'日期格式不正确: {str(e)}')
        
        return result
    
    @classmethod
    def validate_required_fields(
        cls,
        data: Dict[str, Any],
        required_fields: List[str]
    ) -> ValidationResult:
        """验证必填字段"""
        result = ValidationResult()
        
        for field in required_fields:
            if field not in data or data[field] is None or data[field] == '':
                result.add_error(field, f'{field}是必填字段')
        
        return result
    
    @classmethod
    def sanitize_html(cls, text: str) -> str:
        """清理HTML标签"""
        if not text:
            return ""
        
        text = re.sub(r'<script[^>]*>.*?</script>', '', text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'<iframe[^>]*>.*?</iframe>', '', text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'<style[^>]*>.*?</style>', '', text, flags=re.DOTALL | re.IGNORECASE)
        text = re.sub(r'on\w+\s*=\s*["\'][^"\']*["\']', '', text, flags=re.IGNORECASE)
        text = re.sub(r'javascript:', '', text, flags=re.IGNORECASE)
        
        return text
    
    @classmethod
    def sanitize_input(cls, text: str, max_length: Optional[int] = None) -> str:
        """
        清理输入文本
        
        Args:
            text: 输入文本
            max_length: 最大长度限制
        
        Returns:
            清理后的文本
        """
        if not text:
            return ""
        
        text = cls.sanitize_html(text)
        
        text = html.escape(text, quote=True)
        
        text = text.strip()
        
        text = re.sub(r'[\x00-\x08\x0b-\x0c\x0e-\x1f\x7f]', '', text)
        
        if max_length and len(text) > max_length:
            text = text[:max_length]
        
        return text
    
    @classmethod
    def validate_dict(
        cls,
        data: Dict[str, Any],
        schema: Dict[str, Dict[str, Any]]
    ) -> ValidationResult:
        """
        根据schema验证字典
        
        Args:
            data: 要验证的数据
            schema: 验证schema
                {
                    'field_name': {
                        'type': 'string|number|boolean',
                        'required': True/False,
                        'min_length': 0,
                        'max_length': 100,
                        'min': 0,
                        'max': 100,
                        'pattern': re.Pattern,
                        'pattern_message': '错误消息'
                    }
                }
        
        Returns:
            ValidationResult
        """
        result = ValidationResult()
        
        for field, rules in schema.items():
            value = data.get(field)
            
            required = rules.get('required', False)
            field_type = rules.get('type', 'string')
            
            if field_type == 'string':
                min_len = rules.get('min_length', 0)
                max_len = rules.get('max_length')
                pattern = rules.get('pattern')
                pattern_msg = rules.get('pattern_message')
                
                field_result = cls.validate_string(
                    value, field, required, min_len, max_len, pattern, pattern_msg
                )
                if not field_result.is_valid():
                    result.errors.extend(field_result.errors)
                    
            elif field_type == 'number':
                min_val = rules.get('min')
                max_val = rules.get('max')
                
                field_result = cls.validate_quantity(value, field, required, min_val, max_val)
                if not field_result.is_valid():
                    result.errors.extend(field_result.errors)
                    
            elif field_type == 'email':
                field_result = cls.validate_email(value, field, required)
                if not field_result.is_valid():
                    result.errors.extend(field_result.errors)
                    
            elif field_type == 'phone':
                field_result = cls.validate_phone(value, field, required)
                if not field_result.is_valid():
                    result.errors.extend(field_result.errors)
        
        return result


def validate_product_data(data: Dict[str, Any]) -> ValidationResult:
    """验证商品数据"""
    schema = {
        'product_code': {
            'type': 'string',
            'required': True,
            'max_length': 20,
            'pattern': re.compile(r'^[A-Z0-9\-]+$'),
            'pattern_message': '商品编码只能包含字母、数字和连字符'
        },
        'name': {
            'type': 'string',
            'required': True,
            'min_length': 2,
            'max_length': 200
        },
        'category': {
            'type': 'string',
            'required': True
        },
        'unit_price': {
            'type': 'number',
            'required': True,
            'min': Decimal('0.01')
        },
        'cost_price': {
            'type': 'number',
            'required': True,
            'min': Decimal('0')
        }
    }
    
    return InputValidator.validate_dict(data, schema)


def validate_inventory_data(data: Dict[str, Any]) -> ValidationResult:
    """验证库存数据"""
    schema = {
        'product_code': {
            'type': 'string',
            'required': True,
            'max_length': 20
        },
        'warehouse_id': {
            'type': 'string',
            'required': True
        },
        'quantity': {
            'type': 'number',
            'required': True,
            'min': Decimal('0.01')
        }
    }
    
    return InputValidator.validate_dict(data, schema)


def validate_sales_data(data: Dict[str, Any]) -> ValidationResult:
    """验证销售数据"""
    schema = {
        'product_code': {
            'type': 'string',
            'required': True
        },
        'warehouse_id': {
            'type': 'string',
            'required': True
        },
        'quantity': {
            'type': 'number',
            'required': True,
            'min': Decimal('0.01')
        },
        'unit_price': {
            'type': 'number',
            'required': True,
            'min': Decimal('0.01')
        }
    }


def validate_password_strength(password: str, check_length: bool = True) -> Tuple[bool, Optional[str]]:
    """
    验证密码强度

    要求：
    - 最少8个字符
    - 必须包含大写字母
    - 必须包含小写字母
    - 必须包含数字
    - 必须包含特殊字符（可选）

    Args:
        password: 待验证的密码
        check_length: 是否检查最小长度

    Returns:
        (是否通过验证, 错误信息)
    """
    if not password:
        return False, "密码不能为空"

    errors = []

    if check_length and len(password) < 8:
        errors.append("密码长度至少8个字符")

    if len(password) > 128:
        errors.append("密码长度不能超过128个字符")

    if not re.search(r'[a-z]', password):
        errors.append("密码必须包含小写字母")

    if not re.search(r'[A-Z]', password):
        errors.append("密码必须包含大写字母")

    if not re.search(r'\d', password):
        errors.append("密码必须包含数字")

    if not re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        errors.append("密码必须包含特殊字符 (!@#$%^&*() 等)")

    # 检查常见弱密码
    weak_passwords = [
        'password', 'password123', '123456', '12345678', 'qwerty',
        'abc123', 'monkey', '1234567', 'letmein', 'trustno1',
        'dragon', 'baseball', 'iloveyou', 'master', 'sunshine',
        'ashley', 'bailey', 'passw0rd', 'shadow', '123123'
    ]

    if password.lower() in weak_passwords:
        return False, "密码太简单，请使用更复杂的密码"

    # 检查键盘序列
    keyboard_sequences = ['qwerty', 'asdf', 'zxcv', 'qazwsx']
    password_lower = password.lower()
    for seq in keyboard_sequences:
        if seq in password_lower:
            errors.append("密码不能包含键盘序列")

    if errors:
        return False, "; ".join(errors[:3])  # 最多显示3个错误

    return True, None


def get_password_strength_score(password: str) -> int:
    """
    计算密码强度分数 (0-100)

    Returns:
        0-30: 弱密码
        31-60: 中等密码
        61-80: 强密码
        81-100: 非常强密码
    """
    if not password:
        return 0

    score = 0

    # 长度得分
    if len(password) >= 8:
        score += 10
    if len(password) >= 12:
        score += 10
    if len(password) >= 16:
        score += 5

    # 字符类型得分
    if re.search(r'[a-z]', password):
        score += 10
    if re.search(r'[A-Z]', password):
        score += 10
    if re.search(r'\d', password):
        score += 10
    if re.search(r'[!@#$%^&*(),.?":{}|<>]', password):
        score += 15

    # 混合得分
    char_types = sum([
        bool(re.search(r'[a-z]', password)),
        bool(re.search(r'[A-Z]', password)),
        bool(re.search(r'\d', password)),
        bool(re.search(r'[!@#$%^&*(),.?":{}|<>]', password))
    ])

    if char_types >= 3:
        score += 10
    if char_types == 4:
        score += 10

    # 惩罚：重复字符
    if re.search(r'(.)\1{2,}', password):
        score -= 10

    # 惩罚：常见模式
    for pattern in ['123', 'abc', 'qwe']:
        if pattern in password.lower():
            score -= 5

    return max(0, min(100, score))
