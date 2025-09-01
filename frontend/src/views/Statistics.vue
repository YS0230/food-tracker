<template>
  <div class="statistics">
    <div class="toolbar">
      <el-date-picker
        v-model="dateRange"
        type="daterange"
        range-separator="至"
        start-placeholder="開始日期"
        end-placeholder="結束日期"
        format="YYYY-MM-DD"
        value-format="YYYY-MM-DD"
        @change="loadStatistics"
      />
    </div>

    <div v-if="statistics" class="stats-cards">
      <el-card class="stat-card">
        <div class="stat-number">{{ statistics.total_meals }}</div>
        <div class="stat-label">總用餐次數</div>
      </el-card>
      
      <el-card class="stat-card">
        <div class="stat-number">{{ Object.keys(statistics.meal_types_count).length }}</div>
        <div class="stat-label">餐次種類</div>
      </el-card>
      
      <el-card class="stat-card">
        <div class="stat-number">{{ statistics.top_foods.length }}</div>
        <div class="stat-label">不同食物種類</div>
      </el-card>
    </div>

    <div class="charts-container">
      <el-row :gutter="20">
        <el-col :span="24">
          <el-card title="常吃食物 TOP 10" class="chart-card">
            <canvas ref="foodChart" style="height: 500px;"></canvas>
          </el-card>
        </el-col>
      </el-row>
    </div>
  </div>
</template>

<script>
import { ref, onMounted, nextTick, onBeforeUnmount } from 'vue'
import { ElMessage } from 'element-plus'
import { statisticsAPI } from '../api'
import {
  Chart,
  ArcElement,
  Tooltip,
  Legend,
  PieController
} from 'chart.js'

Chart.register(ArcElement, Tooltip, Legend, PieController)

export default {
  name: 'Statistics',
  setup() {
    const dateRange = ref([])
    const statistics = ref(null)
    const foodChart = ref(null)
    let foodChartInstance = null

    const loadStatistics = async () => {
      if (!dateRange.value || dateRange.value.length !== 2) {
        ElMessage.warning('請選擇日期範圍')
        return
      }

      try {
        const params = {
          start_date: dateRange.value[0],
          end_date: dateRange.value[1]
        }
        
        const response = await statisticsAPI.get(params)
        statistics.value = response.data
        
        await nextTick()
        renderFoodChart()
      } catch (error) {
        ElMessage.error('載入統計資料失敗')
      }
    }


    const renderFoodChart = () => {
      if (!statistics.value?.top_foods || !foodChart.value) return

      // 銷毀舊的圖表實例
      if (foodChartInstance) {
        foodChartInstance.destroy()
      }

      // 準備圓餅圖數據
      const top10Foods = statistics.value.top_foods.slice(0, 10)
      const labels = top10Foods.map(item => item[0])
      const data = top10Foods.map(item => item[1])
      
      // 生成顏色
      const colors = [
        '#FF6384', '#36A2EB', '#FFCE56', '#4BC0C0', '#9966FF',
        '#FF9F40', '#FF6384', '#C9CBCF', '#4BC0C0', '#FF6384'
      ]

      const ctx = foodChart.value.getContext('2d')
      foodChartInstance = new Chart(ctx, {
        type: 'pie',
        data: {
          labels: labels,
          datasets: [{
            data: data,
            backgroundColor: colors.slice(0, data.length),
            borderWidth: 1,
            borderColor: '#fff'
          }]
        },
        options: {
          responsive: true,
          maintainAspectRatio: false,
          plugins: {
            tooltip: {
              callbacks: {
                label: function(context) {
                  const label = context.label || ''
                  const value = context.raw
                  const total = context.dataset.data.reduce((a, b) => a + b, 0)
                  const percentage = ((value / total) * 100).toFixed(1)
                  return `${label}: ${value}次 (${percentage}%)`
                }
              }
            },
            legend: {
              position: 'right',
              labels: {
                font: {
                  size: 12
                },
                generateLabels: function(chart) {
                  const data = chart.data
                  if (data.labels.length && data.datasets.length) {
                    return data.labels.map((label, i) => {
                      const dataset = data.datasets[0]
                      const value = dataset.data[i]
                      return {
                        text: `${label} (${value}次)`,
                        fillStyle: dataset.backgroundColor[i],
                        strokeStyle: dataset.borderColor,
                        lineWidth: dataset.borderWidth,
                        index: i
                      }
                    })
                  }
                  return []
                }
              }
            }
          }
        }
      })
    }

    const initDefaultDateRange = () => {
      const today = new Date()
      const lastWeek = new Date(today)
      lastWeek.setDate(today.getDate() - 7)
      
      dateRange.value = [
        lastWeek.toISOString().split('T')[0],
        today.toISOString().split('T')[0]
      ]
    }

    onMounted(() => {
      initDefaultDateRange()
      loadStatistics()
    })

    onBeforeUnmount(() => {
      if (foodChartInstance) {
        foodChartInstance.destroy()
      }
    })

    return {
      dateRange,
      statistics,
      foodChart,
      loadStatistics
    }
  }
}
</script>

<style scoped>
.statistics {
  padding: 20px;
  font-size: 16px;
}

.toolbar {
  margin-bottom: 20px;
}

.stats-cards {
  display: flex;
  gap: 20px;
  margin-bottom: 20px;
}

.stat-card {
  flex: 1;
  text-align: center;
}

.stat-number {
  font-size: 42px;
  font-weight: bold;
  color: #409eff;
}

.stat-label {
  color: #666;
  margin-top: 8px;
  font-size: 19px;
}

.charts-container {
  margin-top: 20px;
}

.chart-card {
  height: 600px;
}

/* 增大字體和提高對比度 */
:deep(.el-date-editor .el-input__inner) {
  font-size: 19px !important;
  color: #000 !important;
}

:deep(.el-card__header) {
  font-size: 20px !important;
  color: #000 !important;
}

</style>