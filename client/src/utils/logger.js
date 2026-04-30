/**
 * 日志工具
 * 支持日志级别控制和生产环境自动禁用
 */

const LOG_LEVELS = {
  DEBUG: 0,
  INFO: 1,
  WARN: 2,
  ERROR: 3,
  NONE: 4
}

const currentLevel = import.meta.env.PROD ? LOG_LEVELS.WARN : LOG_LEVELS.DEBUG

function formatMessage(level, prefix, message, ...args) {
  const timestamp = new Date().toISOString()
  const prefixStr = prefix ? `[${prefix}]` : ''
  const base = `[${timestamp}] ${level}${prefixStr} ${message}`
  return args.length > 0 ? `${base} ${args.join(' ')}` : base
}

const logger = {
  debug(message, ...args) {
    if (currentLevel <= LOG_LEVELS.DEBUG) {
      console.debug(formatMessage('DEBUG', '', message), ...args)
    }
  },

  info(message, ...args) {
    if (currentLevel <= LOG_LEVELS.INFO) {
      console.info(formatMessage('INFO', '', message), ...args)
    }
  },

  warn(message, ...args) {
    if (currentLevel <= LOG_LEVELS.WARN) {
      console.warn(formatMessage('WARN', '', message), ...args)
    }
  },

  error(message, ...args) {
    if (currentLevel <= LOG_LEVELS.ERROR) {
      console.error(formatMessage('ERROR', '', message), ...args)
    }
  }
}

export default logger

export { LOG_LEVELS }
