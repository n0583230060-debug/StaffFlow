import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import he from '../../locales/he.json'

void i18n.use(initReactI18next).init({
  lng: 'he',
  resources: { he: { translation: he } },
  interpolation: { escapeValue: false },
})

document.title = i18n.t('app.title')

export default i18n
