/**
 * 表单验证工具函数
 * 提供常用的验证功能
 *
 * @module validate
 */

/**
 * 验证邮箱格式
 * @param {string} email - 邮箱地址
 * @returns {boolean} 是否有效
 */
export function validateEmail(email) {
  if (!email) return false
  const re = /^[^\s@]+@[^\s@]+\.[^\s@]+$/
  return re.test(email)
}

/**
 * 验证手机号格式（中国大陆）
 * @param {string} phone - 手机号
 * @returns {boolean} 是否有效
 */
export function validatePhone(phone) {
  if (!phone) return false
  const re = /^1[3-9]\d{9}$/
  return re.test(phone)
}

/**
 * 验证密码强度
 * @param {string} password - 密码
 * @returns {Object} { valid: boolean, message: string, level: 'weak' | 'medium' | 'strong' }
 */
export function validatePassword(password) {
  if (!password) {
    return { valid: false, message: '密码不能为空', level: 'weak' }
  }

  const length = password.length
  if (length < 6) {
    return { valid: false, message: '密码长度至少6位', level: 'weak' }
  }

  if (length < 8) {
    return { valid: false, message: '密码长度建议8位以上', level: 'weak' }
  }

  let level = 0
  if (/\d/.test(password)) level++ // 包含数字
  if (/[a-z]/.test(password)) level++ // 包含小写字母
  if (/[A-Z]/.test(password)) level++ // 包含大写字母
  if (/[!@#$%^&*(),.?":{}|<>]/.test(password)) level++ // 包含特殊字符

  if (level < 2) {
    return { valid: true, message: '密码强度：弱', level: 'weak' }
  } else if (level < 4) {
    return { valid: true, message: '密码强度：中', level: 'medium' }
  } else {
    return { valid: true, message: '密码强度：强', level: 'strong' }
  }
}

/**
 * 验证URL格式
 * @param {string} url - URL地址
 * @returns {boolean} 是否有效
 */
export function validateUrl(url) {
  if (!url) return false
  try {
    new URL(url)
    return true
  } catch {
    return false
  }
}

/**
 * 验证商品编码格式（如：PRD-001-2024）
 * @param {string} code - 商品编码
 * @returns {boolean} 是否有效
 */
export function validateProductCode(code) {
  if (!code) return false
  const re = /^[A-Z]{2,4}-\d{3,6}(-\d{2,4})?$/i
  return re.test(code)
}

/**
 * 验证仓库编码格式（如：WH-001）
 * @param {string} code - 仓库编码
 * @returns {boolean} 是否有效
 */
export function validateWarehouseCode(code) {
  if (!code) return false
  const re = /^WH-\d{3,4}$/i
  return re.test(code)
}

/**
 * 验证金额格式（正数，最多2位小数）
 * @param {number|string} amount - 金额
 * @returns {boolean} 是否有效
 */
export function validateAmount(amount) {
  if (amount === null || amount === undefined || amount === '') return false
  const num = parseFloat(amount)
  if (isNaN(num) || num < 0) return false
  const re = /^\d+(\.\d{1,2})?$/
  return re.test(String(amount))
}

/**
 * 验证数量格式（正整数）
 * @param {number|string} quantity - 数量
 * @returns {boolean} 是否有效
 */
export function validateQuantity(quantity) {
  if (quantity === null || quantity === undefined || quantity === '') return false
  const num = parseInt(quantity, 10)
  return !isNaN(num) && num > 0 && num === parseFloat(quantity)
}

/**
 * 检查是否为空值
 * @param {*} value - 值
 * @returns {boolean} 是否为空
 */
export function isEmpty(value) {
  if (value === null || value === undefined) return true
  if (typeof value === 'string') return value.trim() === ''
  if (Array.isArray(value)) return value.length === 0
  if (typeof value === 'object') return Object.keys(value).length === 0
  return false
}

/**
 * 验证身份证号（中国大陆）
 * @param {string} idCard - 身份证号
 * @returns {boolean} 是否有效
 */
export function validateIdCard(idCard) {
  if (!idCard) return false
  const re = /(^\d{15}$)|(^\d{18}$)|(^\d{17}(\d|X|x)$)/
  if (!re.test(idCard)) return false

  // 18位身份证验证（简化版）
  if (idCard.length === 18) {
    const weights = [7, 9, 10, 5, 8, 4, 2, 1, 6, 3, 7, 9, 10, 5, 8, 4, 2]
    const checkCodes = ['1', '0', 'X', '9', '8', '7', '6', '5', '4', '3', '2']

    let sum = 0
    for (let i = 0; i < 17; i++) {
      sum += parseInt(idCard[i], 10) * weights[i]
    }

    const checkCode = checkCodes[sum % 11]
    return idCard[17].toUpperCase() === checkCode
  }

  return true
}

/**
 * 批量验证对象
 * @param {Object} data - 要验证的数据对象
 * @param {Object} rules - 验证规则 { field: { required: boolean, validator: function, message: string } }
 * @returns {Object} { valid: boolean, errors: Object }
 */
export function validateObject(data, rules) {
  const errors = {}

  for (const [field, rule] of Object.entries(rules)) {
    const value = data[field]

    if (rule.required && isEmpty(value)) {
      errors[field] = rule.message || `${field}不能为空`
      continue
    }

    if (rule.validator && !isEmpty(value)) {
      const isValid = typeof rule.validator === 'function'
        ? rule.validator(value)
        : rule.validator.test(value)

      if (!isValid) {
        errors[field] = rule.message || `${field}格式不正确`
      }
    }
  }

  return {
    valid: Object.keys(errors).length === 0,
    errors
  }
}
