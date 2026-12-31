import i18n from 'i18next'
import { initReactI18next } from 'react-i18next'
import he from '../../locales/he.json'

// the page direction and language follow the chosen language (spec 10.5)
function setPageLanguage(lng: string) {
  document.documentElement.lang = lng
  document.documentElement.dir = i18n.dir(lng)
}

i18n.on('languageChanged', setPageLanguage)

void i18n.use(initReactI18next).init({
  lng: 'he',
  resources: { he: { translation: he } },
  interpolation: { escapeValue: false },
})

export default i18n
