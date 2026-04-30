import { createI18n } from 'vue-i18n'
import zhCN from './zh-CN'
import enUS from './en-US'

// Get saved language or default to Chinese
const getSavedLanguage = () => {
  const saved = localStorage.getItem('language')
  if (saved && ['zh-CN', 'en-US'].includes(saved)) {
    return saved
  }
  return 'zh-CN'
}

const i18n = createI18n({
  legacy: false, // Use Composition API mode
  locale: getSavedLanguage(),
  fallbackLocale: 'zh-CN',
  messages: {
    'zh-CN': zhCN,
    'en-US': enUS
  }
})

export const setLanguage = (lang) => {
  if (['zh-CN', 'en-US'].includes(lang)) {
    i18n.global.locale.value = lang
    localStorage.setItem('language', lang)
    document.title = lang === 'zh-CN'
      ? '酒类商品销售与供应链管理系统'
      : 'Liquor Supply Chain Management System'
  }
}

export const getLanguage = () => {
  return i18n.global.locale.value
}

export default i18n
