import { createRouter, createWebHistory } from 'vue-router'
import MealRecords from '../views/MealRecords.vue'
import FoodManagement from '../views/FoodManagement.vue'
import CategoryManagement from '../views/CategoryManagement.vue'
import Statistics from '../views/Statistics.vue'

const routes = [
  {
    path: '/',
    name: 'MealRecords',
    component: MealRecords
  },
  {
    path: '/foods',
    name: 'FoodManagement',
    component: FoodManagement
  },
  {
    path: '/categories',
    name: 'CategoryManagement',
    component: CategoryManagement
  },
  {
    path: '/statistics',
    name: 'Statistics',
    component: Statistics
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

// 路由守衛：檢查所有路由是否需要認證
router.beforeEach((to, from, next) => {
  const token = localStorage.getItem('auth_token')
  
  if (!token) {
    // 如果沒有 token，觸發全域登入對話框
    if (window.checkAuth) {
      window.checkAuth()
    }
    // 允許導航到目標路由，但頁面會顯示需要登入
    next()
  } else {
    next()
  }
})

export default router