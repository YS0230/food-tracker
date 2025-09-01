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

export default router