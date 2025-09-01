import { createApp } from 'vue'
import App from './App.vue'
import router from './router'
import ElementPlus from 'element-plus'
import 'element-plus/dist/index.css'
import './api'

// Suppress ResizeObserver warnings
const resizeObserverErrorHandler = (e) => {
  if (e.message === 'ResizeObserver loop limit exceeded') {
    const resizeObserverErrDiv = document.getElementById('webpack-dev-server-client-overlay-div')
    const resizeObserverErr = document.getElementById('webpack-dev-server-client-overlay')
    if (resizeObserverErr) {
      resizeObserverErr.setAttribute('style', 'display: none;')
    }
    if (resizeObserverErrDiv) {
      resizeObserverErrDiv.setAttribute('style', 'display: none;')
    }
  }
}

// Prevent ResizeObserver errors
const originalResizeObserver = window.ResizeObserver
window.ResizeObserver = class ResizeObserver extends originalResizeObserver {
  constructor(callback) {
    const wrappedCallback = (entries, observer) => {
      window.requestAnimationFrame(() => {
        callback(entries, observer)
      })
    }
    super(wrappedCallback)
  }
}

window.addEventListener('error', resizeObserverErrorHandler)

const app = createApp(App)

app.use(ElementPlus)
app.use(router)
app.mount('#app')