<template>
  <div class="meal-records">
    <div class="toolbar">
      <el-button type="primary" @click="openAddDialog">
        <el-icon><Plus /></el-icon>
        新增飲食紀錄
      </el-button>
      
      <div class="filters">
        <el-date-picker
          v-model="dateRange"
          type="daterange"
          range-separator="至"
          start-placeholder="開始日期"
          end-placeholder="結束日期"
          format="YYYY-MM-DD"
          value-format="YYYY-MM-DD"
          @change="loadMealRecords"
          style="width: 300px"
        />
      </div>
    </div>

    <el-table :data="mealRecords" border style="width: 100%">
      <el-table-column prop="meal_date" label="日期" width="120" />
      <el-table-column prop="meal_type" label="餐次" width="80" />
      <el-table-column label="食物清單" min-width="300">
        <template #default="scope">
          <el-tag
            v-for="item in scope.row.meal_items"
            :key="item.id"
            class="food-tag"
            type="success"
          >
            {{ item.food_name }}
          </el-tag>
        </template>
      </el-table-column>
      <el-table-column prop="notes" label="備註" min-width="200" />
      <el-table-column label="操作" width="150">
        <template #default="scope">
          <el-button size="small" @click="openEditDialog(scope.row)">編輯</el-button>
          <el-button size="small" type="danger" @click="deleteMealRecord(scope.row)">刪除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <!-- 新增/編輯對話框 -->
    <el-dialog v-model="showDialog" :title="dialogTitle" width="600px">
      <el-form :model="formData" label-width="80px">
        <el-form-item label="日期" required>
          <el-date-picker
            v-model="formData.meal_date"
            type="date"
            placeholder="選擇日期"
            format="YYYY-MM-DD"
            value-format="YYYY-MM-DD"
          />
        </el-form-item>
        <el-form-item label="餐次" required>
          <el-select v-model="formData.meal_type" placeholder="選擇餐次">
            <el-option label="早餐" value="早餐" />
            <el-option label="午餐" value="午餐" />
            <el-option label="晚餐" value="晚餐" />
            <el-option label="點心" value="點心" />
          </el-select>
        </el-form-item>
        <el-form-item label="食物">
          <div style="display: flex; gap: 10px;">
            <el-select
              v-model="formData.food_ids"
              multiple
              filterable
              placeholder="輸入關鍵字搜尋食物"
              style="flex: 1"
              :teleported="false"
            >
              <el-option
                v-for="food in foods"
                :key="food.id"
                :label="`${food.name} (${food.categories?.map(c => c.name).join(', ') || food.category_name || ''})`"
                :value="food.id"
              />
            </el-select>
            <el-button @click="openQuickFoodDialog" type="success" plain>
              <el-icon><Plus /></el-icon>
              快速新增
            </el-button>
          </div>
        </el-form-item>
        <el-form-item label="備註">
          <el-input
            v-model="formData.notes"
            type="textarea"
            :rows="3"
            placeholder="備註說明"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showDialog = false">取消</el-button>
        <el-button type="primary" @click="saveMealRecord" :loading="saving">
          確定
        </el-button>
      </template>
    </el-dialog>

    <!-- 快速新增食物對話框 -->
    <el-dialog v-model="showQuickFoodDialog" title="快速新增食物" width="400px">
      <el-form :model="quickFoodData" label-width="80px">
        <el-form-item label="食物名稱" required>
          <el-input
            v-model="quickFoodData.name"
            placeholder="輸入食物名稱"
            maxlength="100"
          />
        </el-form-item>
        <el-form-item label="類別" required>
          <el-select v-model="quickFoodData.category_ids" placeholder="選擇類別" multiple style="width: 100%">
            <el-option
              v-for="category in categories"
              :key="category.id"
              :label="category.name"
              :value="category.id"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="描述">
          <el-input
            v-model="quickFoodData.description"
            type="textarea"
            :rows="2"
            placeholder="食物描述（選填）"
            maxlength="500"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showQuickFoodDialog = false">取消</el-button>
        <el-button type="primary" @click="saveQuickFood" :loading="savingQuickFood">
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
import { mealRecordAPI, foodAPI, foodCategoryAPI } from '../api'

export default {
  name: 'MealRecords',
  components: {
    Plus
  },
  setup() {
    const getThisWeek = () => {
      const today = new Date()
      const day = today.getDay()
      const monday = new Date(today)
      monday.setDate(today.getDate() - (day === 0 ? 6 : day - 1))
      const sunday = new Date(monday)
      sunday.setDate(monday.getDate() + 6)
      
      const formatDate = (date) => {
        const year = date.getFullYear()
        const month = String(date.getMonth() + 1).padStart(2, '0')
        const day = String(date.getDate()).padStart(2, '0')
        return `${year}-${month}-${day}`
      }
      
      return [formatDate(monday), formatDate(sunday)]
    }

    const mealRecords = ref([])
    const foods = ref([])
    const categories = ref([])
    const showDialog = ref(false)
    const showQuickFoodDialog = ref(false)
    const isEdit = ref(false)
    const saving = ref(false)
    const savingQuickFood = ref(false)
    const dateRange = ref(getThisWeek())

    const formData = ref({
      id: null,
      meal_date: '',
      meal_type: '',
      food_ids: [],
      notes: ''
    })

    const quickFoodData = ref({
      name: '',
      category_ids: [],
      description: ''
    })

    const dialogTitle = computed(() => {
      return isEdit.value ? '編輯飲食紀錄' : '新增飲食紀錄'
    })

    const loadMealRecords = async () => {
      try {
        const params = {}
        if (dateRange.value && dateRange.value.length === 2) {
          params.start_date = dateRange.value[0]
          params.end_date = dateRange.value[1]
        }
        
        const response = await mealRecordAPI.getAll(params)
        // 確保 response.data 是陣列
        mealRecords.value = Array.isArray(response.data) ? response.data : []
      } catch (error) {
        ElMessage.error('載入飲食紀錄失敗')
        // 發生錯誤時確保 mealRecords 是空陣列
        mealRecords.value = []
      }
    }

    const loadFoods = async () => {
      try {
        const response = await foodAPI.getAll({ active: true })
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
        meal_date: new Date().toISOString().split('T')[0],
        meal_type: '',
        food_ids: [],
        notes: ''
      }
      showDialog.value = true
    }

    const openEditDialog = (record) => {
      if (!window.checkAuth || !window.checkAuth()) return

      isEdit.value = true
      formData.value = {
        id: record.id,
        meal_date: record.meal_date,
        meal_type: record.meal_type,
        food_ids: record.meal_items.map(item => item.food_id),
        notes: record.notes || ''
      }
      showDialog.value = true
    }

    const saveMealRecord = async () => {
      if (!formData.value.meal_date || !formData.value.meal_type) {
        ElMessage.error('請填寫日期和餐次')
        return
      }

      saving.value = true
      try {
        const data = { ...formData.value }
        delete data.id

        if (isEdit.value) {
          await mealRecordAPI.update(formData.value.id, data)
          ElMessage.success('更新成功')
        } else {
          await mealRecordAPI.create(data)
          ElMessage.success('新增成功')
        }

        showDialog.value = false
        loadMealRecords()
      } catch (error) {
        ElMessage.error(error.response?.data?.error || '操作失敗')
      } finally {
        saving.value = false
      }
    }

    const deleteMealRecord = async (record) => {
      if (!window.checkAuth || !window.checkAuth()) return

      try {
        await ElMessageBox.confirm('確定要刪除這筆飲食紀錄嗎？', '確認刪除', {
          confirmButtonText: '確定',
          cancelButtonText: '取消',
          type: 'warning'
        })

        await mealRecordAPI.delete(record.id)
        ElMessage.success('刪除成功')
        loadMealRecords()
      } catch (error) {
        if (error !== 'cancel') {
          ElMessage.error('刪除失敗')
        }
      }
    }

    const openQuickFoodDialog = () => {
      if (!window.checkAuth || !window.checkAuth()) return

      quickFoodData.value = {
        name: '',
        category_ids: [],
        description: ''
      }
      showQuickFoodDialog.value = true
    }

    const saveQuickFood = async () => {
      if (!quickFoodData.value.name || !quickFoodData.value.category_ids || quickFoodData.value.category_ids.length === 0) {
        ElMessage.error('請填寫食物名稱和至少一個類別')
        return
      }

      savingQuickFood.value = true
      try {
        const response = await foodAPI.create({
          name: quickFoodData.value.name,
          category_ids: quickFoodData.value.category_ids,
          description: quickFoodData.value.description,
          active: true
        })

        ElMessage.success('食物新增成功')
        showQuickFoodDialog.value = false
        
        // 重新載入食物清單
        await loadFoods()
        
        // 自動選中新增的食物
        if (response.data && response.data.id) {
          if (!formData.value.food_ids.includes(response.data.id)) {
            formData.value.food_ids.push(response.data.id)
          }
        }
      } catch (error) {
        ElMessage.error(error.response?.data?.error || '新增食物失敗')
      } finally {
        savingQuickFood.value = false
      }
    }

    onMounted(() => {
      loadMealRecords()
      loadFoods()
      loadCategories()
    })

    return {
      mealRecords,
      foods,
      categories,
      showDialog,
      showQuickFoodDialog,
      isEdit,
      saving,
      savingQuickFood,
      dateRange,
      formData,
      quickFoodData,
      dialogTitle,
      loadMealRecords,
      openAddDialog,
      openEditDialog,
      saveMealRecord,
      deleteMealRecord,
      openQuickFoodDialog,
      saveQuickFood
    }
  }
}
</script>

<style scoped>
.meal-records {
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

.food-tag {
  margin-right: 5px;
  margin-bottom: 3px;
  font-size: 17px !important;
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

:deep(.el-date-editor .el-input__inner) {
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