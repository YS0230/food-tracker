<template>
  <div class="food-management">
    <div class="toolbar">
      <el-button type="primary" @click="openAddDialog">
        <el-icon><Plus /></el-icon>
        新增食物
      </el-button>
      
      <div class="filters">
        <el-select v-model="filterCategory" placeholder="食物類別" @change="loadFoods" clearable>
          <el-option
            v-for="category in categories"
            :key="category.id"
            :label="category.name"
            :value="category.id"
          />
        </el-select>
        <el-input
          v-model="searchKeyword"
          placeholder="搜尋食物名稱"
          @input="loadFoods"
          clearable
          style="width: 200px"
        />
      </div>
    </div>

    <el-table :data="foods" border style="width: 100%">
      <el-table-column prop="name" label="食物名稱" min-width="200" />
      <el-table-column prop="categories" label="類別" width="500">
        <template #default="scope">
          <el-tag v-for="category in scope.row.categories" :key="category.id" size="small" style="margin-right: 5px;">
            {{ category.name }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="description" label="描述" min-width="100" />
      <el-table-column prop="active" label="狀態" width="80">
        <template #default="scope">
          <el-tag :type="scope.row.active ? 'success' : 'danger'">
            {{ scope.row.active ? '啟用' : '停用' }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column label="操作" width="180">
        <template #default="scope">
          <el-button size="small" @click="openEditDialog(scope.row)">編輯</el-button>
          <el-button size="small" type="danger" @click="deleteFood(scope.row)">刪除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 新增/編輯對話框 -->
    <el-dialog v-model="showDialog" :title="dialogTitle" width="500px">
      <el-form :model="formData" label-width="80px">
        <el-form-item label="食物名稱" required>
          <el-input v-model="formData.name" placeholder="請輸入食物名稱" />
        </el-form-item>
        <el-form-item label="類別" required>
          <el-select v-model="formData.category_ids" placeholder="選擇類別" multiple>
            <el-option
              v-for="category in activeCategories"
              :key="category.id"
              :label="category.name"
              :value="category.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="描述">
          <el-input
            v-model="formData.description"
            type="textarea"
            :rows="3"
            placeholder="食物描述"
          />
        </el-form-item>
        <el-form-item label="狀態">
          <el-switch v-model="formData.active" active-text="啟用" inactive-text="停用" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="saveFood" :loading="saving">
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
import { foodAPI, foodCategoryAPI } from '../api'

export default {
  name: 'FoodManagement',
  components: {
    Plus
  },
  setup() {
    const foods = ref([])
    const categories = ref([])
    const showDialog = ref(false)
    const isEdit = ref(false)
    const saving = ref(false)
    const filterCategory = ref('')
    const searchKeyword = ref('')

    const formData = ref({
      id: null,
      name: '',
      category_ids: [],
      description: '',
      active: true
    })

    const dialogTitle = computed(() => {
      return isEdit.value ? '編輯食物' : '新增食物'
    })

    const activeCategories = computed(() => {
      return categories.value.filter(cat => cat.active)
    })

    const loadFoods = async () => {
      try {
        const params = {}
        if (filterCategory.value) {
          params.category_id = filterCategory.value
        }
        if (searchKeyword.value.trim()) {
          params.search = searchKeyword.value.trim()
        }
        
        const response = await foodAPI.getAll(params)
        // 確保 response.data 是陣列
        foods.value = Array.isArray(response.data) ? response.data : []
      } catch (error) {
        ElMessage.error('載入食物清單失敗')
        // 發生錯誤時確保 foods 是空陣列
        foods.value = []
      }
    }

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
        category_ids: [],
        description: '',
        active: true
      }
      showDialog.value = true
    }

    const openEditDialog = (food) => {
      if (!window.checkAuth || !window.checkAuth()) return

      isEdit.value = true
      formData.value = {
        id: food.id,
        name: food.name,
        category_ids: food.category_ids || [food.category_id],
        description: food.description || '',
        active: food.active
      }
      showDialog.value = true
    }

    const saveFood = async () => {
      if (!formData.value.name || !formData.value.category_ids || formData.value.category_ids.length === 0) {
        ElMessage.error('請填寫食物名稱和至少一個類別')
        return
      }

      saving.value = true
      try {
        const data = { ...formData.value }
        delete data.id

        if (isEdit.value) {
          await foodAPI.update(formData.value.id, data)
          ElMessage.success('更新成功')
        } else {
          await foodAPI.create(data)
          ElMessage.success('新增成功')
        }

        showDialog.value = false
        loadFoods()
      } catch (error) {
        ElMessage.error(error.response?.data?.error || '操作失敗')
      } finally {
        saving.value = false
      }
    }

    const deleteFood = async (food) => {
      if (!window.checkAuth || !window.checkAuth()) return

      try {
        await ElMessageBox.confirm('確定要刪除這個食物嗎？', '確認刪除', {
          confirmButtonText: '確定',
          cancelButtonText: '取消',
          type: 'warning'
        })

        await foodAPI.delete(food.id)
        ElMessage.success('刪除成功')
        loadFoods()
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error(error.response?.data?.error || '刪除失敗')
        }
      }
    }

    onMounted(() => {
      loadFoods()
      loadCategories()
    })

    return {
      foods,
      categories,
      showDialog,
      isEdit,
      saving,
      filterCategory,
      searchKeyword,
      formData,
      dialogTitle,
      activeCategories,
      loadFoods,
      openAddDialog,
      openEditDialog,
      saveFood,
      deleteFood
    }
  }
}
</script>

<style scoped>
.food-management {
  padding: 20px;
  font-size: 16px;
}

.toolbar {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}

.filters {
  display: flex;
  gap: 10px;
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