<template>
  <div id="app">
    <el-container>
      <el-header class="header">
        <div class="header-left">
          <h1>飲食追蹤系統</h1>
        </div>
        <div class="header-right">
          <el-button v-if="!isLoggedIn" @click="showLoginDialog = true" type="primary">
            登入
          </el-button>
          <el-button v-else @click="logout" type="danger">
            登出
          </el-button>
        </div>
      </el-header>
      
      <el-container>
        <el-aside width="200px" class="sidebar">
          <el-menu
            :default-active="$route.path"
            router
            class="el-menu-vertical"
          >
            <el-menu-item index="/">
              <el-icon><House /></el-icon>
              <span>飲食紀錄</span>
            </el-menu-item>
            <el-menu-item index="/foods">
              <el-icon><Food /></el-icon>
              <span>食物管理</span>
            </el-menu-item>
            <el-menu-item index="/categories">
              <el-icon><List /></el-icon>
              <span>類別管理</span>
            </el-menu-item>
            <el-menu-item index="/statistics">
              <el-icon><DataAnalysis /></el-icon>
              <span>統計分析</span>
            </el-menu-item>
          </el-menu>
        </el-aside>
        
        <el-main class="main-content">
          <div v-if="!isLoggedIn" class="login-required">
            <el-alert
              title="需要登入"
              description="請先登入以使用系統功能"
              type="warning"
              :closable="false"
              show-icon
            />
            <div style="margin-top: 20px; text-align: center;">
              <el-button type="primary" @click="showLoginDialog = true">
                立即登入
              </el-button>
            </div>
          </div>
          <router-view v-else />
        </el-main>
      </el-container>
    </el-container>

    <!-- 登入對話框 -->
    <el-dialog v-model="showLoginDialog" title="系統登入" width="400px">
      <el-form @submit.prevent="login">
        <el-form-item label="帳號">
          <el-input v-model="loginForm.username" placeholder="請輸入帳號" />
        </el-form-item>
        <el-form-item label="密碼">
          <el-input
            v-model="loginForm.password"
            type="password"
            placeholder="請輸入密碼"
            @keyup.enter="login"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showLoginDialog = false">取消</el-button>
        <el-button type="primary" @click="login" :loading="loginLoading">
          登入
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import { House, Food, List, DataAnalysis } from '@element-plus/icons-vue'
import { authAPI } from './api'

export default {
  name: 'App',
  components: {
    House,
    Food,
    List,
    DataAnalysis
  },
  setup() {
    const router = useRouter()
    const showLoginDialog = ref(false)
    const loginLoading = ref(false)
    const loginForm = ref({
      username: '',
      password: ''
    })

    // 使用響應式的 ref 來追蹤登入狀態
    const isLoggedIn = ref(!!localStorage.getItem('auth_token'))

    const login = async () => {
      if (!loginForm.value.username || !loginForm.value.password) {
        ElMessage.error('請填寫帳號和密碼')
        return
      }

      loginLoading.value = true
      try {
        const response = await authAPI.login(loginForm.value)
        localStorage.setItem('auth_token', response.data.token)
        isLoggedIn.value = true  // 更新響應式狀態
        ElMessage.success('登入成功')
        showLoginDialog.value = false
        loginForm.value = { username: '', password: '' }
      } catch (error) {
        ElMessage.error(error.response?.data?.error || '登入失敗')
      } finally {
        loginLoading.value = false
      }
    }

    const logout = () => {
      localStorage.removeItem('auth_token')
      isLoggedIn.value = false  // 更新響應式狀態
      ElMessage.success('已登出')
      router.push('/')
    }

    // 監聽需要權限的操作，自動彈出登入對話框
    const checkAuthAndShowDialog = () => {
      if (!isLoggedIn.value) {
        showLoginDialog.value = true
        return false
      }
      return true
    }

    // 全域提供權限檢查方法和狀態更新方法
    window.checkAuth = checkAuthAndShowDialog
    window.updateAuthStatus = (status) => {
      isLoggedIn.value = status
    }

    return {
      showLoginDialog,
      loginLoading,
      loginForm,
      isLoggedIn,
      login,
      logout
    }
  }
}
</script>

<style scoped>
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  background-color: #409eff;
  color: white;
  padding: 0 20px;
}

.header h1 {
  margin: 0;
  font-size: 28px;
}

.sidebar {
  background-color: #f5f5f5;
  min-height: calc(100vh - 60px);
}

.main-content {
  padding: 20px;
  background-color: #fff;
}

.el-menu-vertical {
  border-right: none;
}

.login-required {
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  min-height: 400px;
  padding: 40px;
}

/* 增大字體和提高對比度 */
:deep(.el-menu-item) {
  font-size: 18px !important;
  color: #000 !important;
}

:deep(.el-button) {
  font-size: 18px !important;
}

:deep(.el-input__inner) {
  font-size: 19px !important;
  color: #000 !important;
}

:deep(.el-form-item__label) {
  font-size: 19px !important;
  color: #000 !important;
}

:deep(.el-dialog__title) {
  font-size: 22px !important;
}

:deep(.el-alert__title) {
  font-size: 20px !important;
}

:deep(.el-alert__description) {
  font-size: 17px !important;
}
</style>