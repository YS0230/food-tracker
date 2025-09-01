<template>
  <div class="category-management">
    <div class="toolbar">
      <el-button type="primary" @click="openAddDialog">
        <el-icon><Plus /></el-icon>
        新增類別
      </el-button>
    </div>

    <el-table :data="categories" border style="width: 100%">
      <el-table-column prop="name" label="類別名稱" min-width="100" />
      <el-table-column prop="active" label="狀態" width="100">
        <template #default="scope">
          <el-tag :type="scope.row.active ? 'success' : 'danger'">
            {{ scope.row.active ? '啟用' : '停用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="created_at" label="建立時間" width="200">
        <template #default="scope">
          {{ new Date(scope.row.created_at).toLocaleString() }}
        </template>
      </el-table-column>
      <el-table-column label="操作" width="180">
        <template #default="scope">
          <el-button size="small" @click="openEditDialog(scope.row)">編輯</el-button>
          <el-button size="small" type="danger" @click="deleteCategory(scope.row)">刪除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 新增/編輯對話框 -->
    <el-dialog v-model="showDialog" :title="dialogTitle" width="400px">
      <el-form :model="formData" label-width="80px">
        <el-form-item label="類別名稱" required>
          <el-input v-model="formData.name" placeholder="請輸入類別名稱" />
        </el-form-item>
        <el-form-item label="狀態">
          <el-switch v-model="formData.active" active-text="啟用" inactive-text="停用" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="saveCategory" :loading="saving">
          確定
        </el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script>
import { ref, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus } from '@element-plus/icons-vue'
import { foodCategoryAPI } from '../api'

export default {
  name: 'CategoryManagement',
  components: {
    Plus
  },
  setup() {
    const categories = ref([])
    const showDialog = ref(false)
    const isEdit = ref(false)
    const saving = ref(false)

    const formData = ref({
      id: null,
      name: '',
      active: true
    })

    const dialogTitle = computed(() => {
      return isEdit.value ? '編輯類別' : '新增類別'
    })

    const loadCategories = async () => {
      try {
        const response = await foodCategoryAPI.getAll()
        // 確保 response.data 是陣列
        categories.value = Array.isArray(response.data) ? response.data : []
      } catch (error) {
        ElMessage.error('載入類別清單失敗')
        // 發生錯誤時確保 categories 是空陣列
        categories.value = []
      }
    }

    const openAddDialog = () => {
      if (!window.checkAuth || !window.checkAuth()) return

      isEdit.value = false
      formData.value = {
        id: null,
        name: '',
        active: true
      }
      showDialog.value = true
    }

    const openEditDialog = (category) => {
      if (!window.checkAuth || !window.checkAuth()) return

      isEdit.value = true
      formData.value = {
        id: category.id,
        name: category.name,
        active: category.active
      }
      showDialog.value = true
    }

    const saveCategory = async () => {
      if (!formData.value.name.trim()) {
        ElMessage.error('請填寫類別名稱')
        return
      }

      saving.value = true
      try {
        const data = { ...formData.value }
        delete data.id

        if (isEdit.value) {
          await foodCategoryAPI.update(formData.value.id, data)
          ElMessage.success('更新成功')
        } else {
          await foodCategoryAPI.create(data)
          ElMessage.success('新增成功')
        }

        showDialog.value = false
        loadCategories()
      } catch (error) {
        ElMessage.error(error.response?.data?.error || '操作失敗')
      } finally {
        saving.value = false
      }
    }

    const deleteCategory = async (category) => {
      if (!window.checkAuth || !window.checkAuth()) return

      try {
        await ElMessageBox.confirm('確定要刪除這個類別嗎？', '確認刪除', {
          confirmButtonText: '確定',
          cancelButtonText: '取消',
          type: 'warning'
        })

        await foodCategoryAPI.delete(category.id)
        ElMessage.success('刪除成功')
        loadCategories()
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error(error.response?.data?.error || '刪除失敗')
        }
      }
    }

    onMounted(() => {
      loadCategories()
    })

    return {
      categories,
      showDialog,
      isEdit,
      saving,
      formData,
      dialogTitle,
      loadCategories,
      openAddDialog,
      openEditDialog,
      saveCategory,
      deleteCategory
    }
  }
}
</script>

<style scoped>
.category-management {
  padding: 20px;
  font-size: 16px;
}

.toolbar {
  margin-bottom: 20px;
}

/* 增大字體和提高對比度 */
:deep(.el-table th) {
  font-size: 20px !important;
  color: #000 !important;
}

:deep(.el-table td) {
  font-size: 19px !important;
  color: #333 !important;
}

:deep(.el-button) {
  font-size: 18px !important;
}

:deep(.el-tag) {
  font-size: 17px !important;
}

:deep(.el-input__inner) {
  font-size: 19px !important;
  color: #000 !important;
}

:deep(.el-select .el-input__inner) {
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
</style>