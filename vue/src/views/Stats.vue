<template>
  <div class="stats-page">
    <el-page-header content="成绩统计" @back="$router.back()" />

    <el-card style="margin-top: 16px" v-loading="loading">
      <template #header>成绩分布直方图</template>
      <div ref="distRef" class="chart"></div>
    </el-card>

    <el-card style="margin-top: 16px" v-loading="loading">
      <template #header>成绩趋势折线图</template>
      <div ref="trendRef" class="chart"></div>
    </el-card>

    <el-card style="margin-top: 16px" v-loading="loading">
      <template #header>
        <div class="card-header">
          <span>班级/个人对比雷达图</span>
          <el-select v-model="selectedUserId" placeholder="选择学生" style="width: 220px" filterable>
            <el-option v-for="s in students" :key="s.userId" :label="s.name" :value="s.userId" />
          </el-select>
        </div>
      </template>
      <div ref="radarRef" class="chart radar"></div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onBeforeUnmount, nextTick, watch } from 'vue'
import { useRoute } from 'vue-router'
import request from '@/utils/request'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'

const route = useRoute()
const examId = computed(() => route.params.id)

const loading = ref(false)
const students = ref([])
const distribution = ref({})
const typeMaxScores = ref({})
const selectedUserId = ref(null)

const distRef = ref(null)
const trendRef = ref(null)
const radarRef = ref(null)

const distChart = ref(null)
const trendChart = ref(null)
const radarChart = ref(null)

const typeNameMap = {
  single: '单选题',
  multi: '多选题',
  judge: '判断题',
  short: '简答题'
}

const orderedTypes = computed(() => {
  const keys = Object.keys(typeMaxScores.value || {})
  const order = ['single', 'multi', 'judge', 'short']
  const typeSet = new Set(keys.length ? keys : order)
  return order.filter(t => typeSet.has(t))
})

const loadData = async () => {
  loading.value = true
  try {
    const res = await request.get(`/exams/${examId.value}/score-data`)
    if (res.code !== '200') return

    const data = res.data || {}
    if (!data.exam || data.exam.status !== 2) {
      ElMessage.warning('考试结束后才可查看成绩统计')
      return
    }

    students.value = data.students || []
    distribution.value = data.distribution || {}
    typeMaxScores.value = data.typeMaxScores || {}
    if (students.value.length && selectedUserId.value == null) {
      selectedUserId.value = students.value[0].userId
    }

    await nextTick()
    initCharts()
    renderAllCharts()
  } finally {
    loading.value = false
  }
}

const initCharts = () => {
  if (distRef.value && !distChart.value) distChart.value = echarts.init(distRef.value)
  if (trendRef.value && !trendChart.value) trendChart.value = echarts.init(trendRef.value)
  if (radarRef.value && !radarChart.value) radarChart.value = echarts.init(radarRef.value)
}

const renderDistributionChart = () => {
  if (!distChart.value) return
  const categories = ['0-59', '60-69', '70-79', '80-89', '90-100']
  const data = categories.map(k => distribution.value?.[k] || 0)
  distChart.value.setOption({
    tooltip: { trigger: 'axis' },
    xAxis: { type: 'category', data: categories },
    yAxis: { type: 'value' },
    series: [
      {
        type: 'bar',
        data,
        barMaxWidth: 48
      }
    ]
  })
}

const renderTrendChart = () => {
  if (!trendChart.value) return
  const list = [...students.value].filter(s => s.submitTime)
  const xData = list.map(s => new Date(s.submitTime).toLocaleString())
  const yData = list.map(s => s.totalScore || 0)
  trendChart.value.setOption({
    tooltip: { trigger: 'axis' },
    grid: { left: 40, right: 20, top: 20, bottom: 70 },
    xAxis: {
      type: 'category',
      data: xData,
      axisLabel: { rotate: 30 }
    },
    yAxis: { type: 'value' },
    dataZoom: [
      { type: 'inside' },
      { type: 'slider', height: 18 }
    ],
    series: [
      {
        type: 'line',
        data: yData,
        smooth: true,
        symbolSize: 6
      }
    ]
  })
}

const calcClassAverageTypeScores = () => {
  const types = orderedTypes.value
  const sums = Object.fromEntries(types.map(t => [t, 0]))
  const count = students.value.length || 1
  for (const s of students.value) {
    const ts = s.typeScores || {}
    for (const t of types) {
      sums[t] += ts[t] || 0
    }
  }
  return Object.fromEntries(types.map(t => [t, Number((sums[t] / count).toFixed(2))]))
}

const renderRadarChart = () => {
  if (!radarChart.value) return

  const types = orderedTypes.value
  const indicators = types.map(t => ({
    name: typeNameMap[t] || t,
    max: Math.max(typeMaxScores.value?.[t] || 0, 1)
  }))

  const classAvg = calcClassAverageTypeScores()
  const selected = students.value.find(s => s.userId === selectedUserId.value) || {}
  const selectedScores = selected.typeScores || {}

  const classValues = types.map(t => classAvg[t] || 0)
  const studentValues = types.map(t => selectedScores[t] || 0)

  radarChart.value.setOption({
    tooltip: {},
    legend: { data: ['班级平均', selected.name || '个人'] },
    radar: { indicator: indicators },
    series: [
      {
        type: 'radar',
        data: [
          { value: classValues, name: '班级平均' },
          { value: studentValues, name: selected.name || '个人' }
        ]
      }
    ]
  })
}

const renderAllCharts = () => {
  renderDistributionChart()
  renderTrendChart()
  renderRadarChart()
}

const handleResize = () => {
  distChart.value?.resize()
  trendChart.value?.resize()
  radarChart.value?.resize()
}

watch(selectedUserId, () => {
  renderRadarChart()
})

onMounted(() => {
  loadData()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  distChart.value?.dispose()
  trendChart.value?.dispose()
  radarChart.value?.dispose()
  distChart.value = null
  trendChart.value = null
  radarChart.value = null
})
</script>

<style scoped>
.stats-page {
  padding: 8px;
}
.chart {
  height: 320px;
}
.radar {
  height: 380px;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  width: 100%;
}
</style>
