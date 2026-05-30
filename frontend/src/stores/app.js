import { defineStore } from 'pinia'

export const useAppStore = defineStore('app', {
  state: () => ({
    sidebar: {
      opened: localStorage.getItem('sidebarStatus') ? !!+localStorage.getItem('sidebarStatus') : true,
      withoutAnimation: false
    },
    theme: localStorage.getItem('theme') || 'light',
    language: localStorage.getItem('language') || 'zh-cn',
    size: localStorage.getItem('size') || 'default'
  }),
  actions: {
    toggleSidebar() {
      this.sidebar.opened = !this.sidebar.opened
      this.sidebar.withoutAnimation = false
      if (this.sidebar.opened) {
        localStorage.setItem('sidebarStatus', '1')
      } else {
        localStorage.setItem('sidebarStatus', '0')
      }
    },
    closeSidebar({ withoutAnimation }) {
      localStorage.setItem('sidebarStatus', '0')
      this.sidebar.opened = false
      this.sidebar.withoutAnimation = withoutAnimation
    },
    setTheme(theme) {
      this.theme = theme
      localStorage.setItem('theme', theme)
      document.documentElement.setAttribute('data-theme', theme)
    },
    setLanguage(language) {
      this.language = language
      localStorage.setItem('language', language)
    },
    setSize(size) {
      this.size = size
      localStorage.setItem('size', size)
    }
  },
  persist: {
    key: 'app-store',
    storage: localStorage,
    paths: ['sidebar', 'theme', 'language', 'size']
  }
})
