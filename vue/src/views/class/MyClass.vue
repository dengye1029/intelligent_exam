<template>
  <div class="my-class">
    <el-card v-if="!hasJoinedClass" class="join-card">
      <template #header>
        <div class="card-header">
          <span>加入班级</span>
        </div>
      </template>
      <div class="join-content">
        <el-result icon="info" title="您暂未加入班级" sub-title="请输入班级码加入班级">
          <template #extra>
             <el-input v-model="classCode" placeholder="请输入5位班级码" maxlength="5" style="width: 200px; margin-right: 10px" />
             <el-button type="primary" @click="joinClass">加入班级</el-button>
          </template>
        </el-result>
      </div>
    </el-card>

    <el-card v-else class="info-card">
      <template #header>
        <div class="card-header">
          <span>我的班级</span>
          <el-button type="danger" @click="quitClass">退出班级</el-button>
        </div>
      </template>
      <div class="class-info">
        <el-skeleton :loading="overviewLoading" animated>
          <template #template>
            <el-skeleton-item variant="text" style="width: 60%" />
            <el-skeleton-item variant="text" style="width: 40%" />
          </template>
          <template #default>
            <el-descriptions :column="3" border>
              <el-descriptions-item label="班级名称">{{ overview.className }}</el-descriptions-item>
              <el-descriptions-item label="当前学期">{{ overview.term }}</el-descriptions-item>
              <el-descriptions-item label="班主任">{{ overview.headTeacherName }}</el-descriptions-item>
            </el-descriptions>
          </template>
        </el-skeleton>
      </div>
    </el-card>

    <el-card v-if="hasJoinedClass" class="record-card">
      <template #header>
        <div class="card-header">
          <span>考试记录</span>
          <el-button type="primary" plain @click="toggleExamView">{{ examViewMode === 'list' ? '切换视图' : '返回列表' }}</el-button>
        </div>
      </template>

      <div v-if="examViewMode === 'list'">
        <el-skeleton :loading="examLoading" animated>
          <template #template>
            <el-skeleton-item variant="text" style="width: 30%" />
            <el-skeleton-item variant="rect" style="height: 220px; margin-top: 12px" />
          </template>
          <template #default>
            <el-result v-if="examError" icon="error" title="加载失败" sub-title="请重试">
              <template #extra>
                <el-button type="primary" @click="loadExamRecords">重试</el-button>
              </template>
            </el-result>

            <el-table
              v-else
              :data="examRecords"
              border
              stripe
              row-key="examId"
            >
              <el-table-column prop="examName" label="考试名称" min-width="180" />
              <el-table-column label="考试时间" width="220">
                <template #default="scope">
                  {{ formatRange(scope.row.startTime, scope.row.endTime) }}
                </template>
              </el-table-column>
              <el-table-column prop="totalScore" label="总分" width="80" />
              <el-table-column prop="score" label="得分" width="80" />
              <el-table-column label="正确率" width="100">
                <template #default="scope">
                  {{ formatPercent(scope.row.accuracy) }}
                </template>
              </el-table-column>
              <el-table-column prop="wrongCount" label="错题数" width="90" />
              <el-table-column label="操作" width="120" fixed="right">
                <template #default="scope">
                  <el-button size="small" type="primary" @click="viewExamDetail(scope.row)">查看详情</el-button>
                </template>
              </el-table-column>
            </el-table>

            <el-pagination
              v-model:current-page="examPage"
              v-model:page-size="pageSize"
              :total="examTotal"
              layout="total, prev, pager, next"
              style="margin-top: 12px; justify-content: flex-end"
              @current-change="handleExamPageChange"
            />
          </template>
        </el-skeleton>
      </div>

      <div v-else class="chart-view">
        <el-skeleton :loading="examChartLoading" animated>
          <template #template>
            <el-skeleton-item variant="rect" style="height: 360px" />
          </template>
          <template #default>
            <el-result v-if="examChartError" icon="error" title="加载失败" sub-title="请重试">
              <template #extra>
                <el-button type="primary" @click="loadExamCharts">重试</el-button>
              </template>
            </el-result>

            <el-tabs v-else v-model="examChartTab">
              <el-tab-pane label="成绩趋势" name="trend">
                <el-empty v-if="examTrend.length === 0" description="暂无数据" />
                <div v-else ref="trendRef" class="chart chart-large"></div>
              </el-tab-pane>
              <el-tab-pane label="能力雷达" name="radar">
                <el-empty v-if="!examRadar || (examRadar.myRates || []).every(v => Number(v) === 0) && (examRadar.classRates || []).every(v => Number(v) === 0)" description="暂无数据" />
                <div v-else ref="radarRef" class="chart chart-large"></div>
              </el-tab-pane>
            </el-tabs>
          </template>
        </el-skeleton>
      </div>
    </el-card>

    <el-card v-if="hasJoinedClass" class="record-card">
      <template #header>
        <div class="card-header">
          <span>练习记录</span>
          <el-button type="primary" plain @click="openRankDrawer">查看排行</el-button>
        </div>
      </template>

      <el-skeleton :loading="practiceLoading" animated>
        <template #template>
          <el-skeleton-item variant="text" style="width: 30%" />
          <el-skeleton-item variant="rect" style="height: 220px; margin-top: 12px" />
        </template>
        <template #default>
          <el-result v-if="practiceError" icon="error" title="加载失败" sub-title="请重试">
            <template #extra>
              <el-button type="primary" @click="loadPracticeRecords">重试</el-button>
            </template>
          </el-result>

          <el-table
            v-else
            :data="practiceRecords"
            border
            stripe
            row-key="practiceId"
          >
            <el-table-column prop="practiceName" label="练习名称" min-width="160" />
            <el-table-column prop="practiceTime" label="练习时间" width="180">
              <template #default="scope">
                {{ formatTime(scope.row.practiceTime) }}
              </template>
            </el-table-column>
            <el-table-column prop="questionCount" label="题量" width="80" />
            <el-table-column prop="correctCount" label="正确题数" width="100" />
            <el-table-column label="正确率" width="100">
              <template #default="scope">
                {{ formatPercent(scope.row.accuracy) }}
              </template>
            </el-table-column>
            <el-table-column label="耗时" width="100">
              <template #default="scope">
                {{ formatDuration(scope.row.durationSeconds) }}
              </template>
            </el-table-column>
            <el-table-column label="操作" width="120" fixed="right">
              <template #default="scope">
                <el-button size="small" type="primary" @click="viewPracticeDetail(scope.row)">查看详情</el-button>
              </template>
            </el-table-column>
          </el-table>

          <el-pagination
            v-model:current-page="practicePage"
            v-model:page-size="pageSize"
            :total="practiceTotal"
            layout="total, prev, pager, next"
            style="margin-top: 12px; justify-content: flex-end"
            @current-change="handlePracticePageChange"
          />
        </template>
      </el-skeleton>
    </el-card>

    <el-drawer v-model="rankDrawerVisible" title="练习排行榜" direction="rtl" size="420px" @open="handleRankOpen">
      <el-tabs v-model="rankType" @tab-change="loadRank">
        <el-tab-pane label="练习题数排行" name="questionCount" />
        <el-tab-pane label="正确率排行" name="accuracy" />
      </el-tabs>

      <el-skeleton :loading="rankLoading" animated>
        <template #template>
          <el-skeleton-item variant="rect" style="height: 260px" />
        </template>
        <template #default>
          <el-result v-if="rankError" icon="error" title="加载失败" sub-title="请重试">
            <template #extra>
              <el-button type="primary" @click="loadRank">重试</el-button>
            </template>
          </el-result>
          <el-table
            v-else
            :data="rankList"
            border
            stripe
            size="small"
            :row-class-name="rankRowClassName"
          >
            <el-table-column prop="rank" label="排名" width="70" />
            <el-table-column prop="name" label="学生姓名" />
            <el-table-column prop="questionCount" label="练习题数" width="90" />
            <el-table-column label="整体正确率" width="100">
              <template #default="scope">
                {{ formatPercent(scope.row.accuracy) }}
              </template>
            </el-table-column>
          </el-table>
        </template>
      </el-skeleton>
    </el-drawer>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onBeforeUnmount, nextTick, watch } from 'vue'
import request from '@/utils/request'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useRouter } from 'vue-router'
import * as echarts from 'echarts'
import { trackEvent } from '@/utils/track'

const hasJoinedClass = ref(false)
const classInfo = ref({})
const classCode = ref('')

const router = useRouter()

const pageSize = ref(10)

const overviewLoading = ref(false)
const overview = reactive({
  classId: null,
  className: '',
  term: '',
  headTeacherName: ''
})

const examViewMode = ref('list')
const examLoading = ref(false)
const examError = ref(false)
const examRecords = ref([])
const examPage = ref(1)
const examTotal = ref(0)

const examChartLoading = ref(false)
const examChartError = ref(false)
const examChartTab = ref('trend')
const examTrend = ref([])
const examRadar = ref(null)
const trendRef = ref(null)
const radarRef = ref(null)
const trendChart = ref(null)
const radarChart = ref(null)

const practiceLoading = ref(false)
const practiceError = ref(false)
const practiceRecords = ref([])
const practicePage = ref(1)
const practiceTotal = ref(0)

const rankDrawerVisible = ref(false)
const rankType = ref('questionCount')
const rankLoading = ref(false)
const rankError = ref(false)
const rankList = ref([])

const loadOverview = async () => {
  overviewLoading.value = true
  try {
    const res = await request.get('/class/overview')
    if (res.code !== '200') return
    if (!res.data) {
      hasJoinedClass.value = false
      Object.assign(overview, { classId: null, className: '', term: '', headTeacherName: '' })
      return
    }
    hasJoinedClass.value = true
    Object.assign(overview, res.data)
  } catch (e) {
    hasJoinedClass.value = false
  } finally {
    overviewLoading.value = false
  }
}

const loadMyClass = async () => {
  await loadOverview()
  if (hasJoinedClass.value) {
    loadExamRecords()
    loadPracticeRecords()
  }
}

const loadExamRecords = async () => {
  examLoading.value = true
  examError.value = false
  try {
    const res = await request.get('/exam/records', { params: { page: examPage.value, pageSize: pageSize.value } })
    examRecords.value = res.data?.records || []
    examTotal.value = res.data?.total || 0
  } catch (e) {
    examError.value = true
  } finally {
    examLoading.value = false
  }
}

const loadPracticeRecords = async () => {
  practiceLoading.value = true
  practiceError.value = false
  try {
    const res = await request.get('/practice/records', { params: { page: practicePage.value, pageSize: pageSize.value } })
    practiceRecords.value = res.data?.records || []
    practiceTotal.value = res.data?.total || 0
  } catch (e) {
    practiceError.value = true
  } finally {
    practiceLoading.value = false
  }
}

const handleExamPageChange = () => {
  trackEvent('class_exam_page_change', { page: examPage.value })
  loadExamRecords()
}

const handlePracticePageChange = () => {
  trackEvent('class_practice_page_change', { page: practicePage.value })
  loadPracticeRecords()
}

const toggleExamView = () => {
  examViewMode.value = examViewMode.value === 'list' ? 'chart' : 'list'
  trackEvent('class_exam_view_switch', { mode: examViewMode.value })
  if (examViewMode.value === 'chart') {
    if (examTrend.value.length > 0 || examRadar.value) {
      nextTick(() => {
        renderExamTrend()
        renderExamRadar()
        handleResize()
      })
    } else {
      loadExamCharts()
    }
  }
}

const loadExamCharts = async () => {
  examChartLoading.value = true
  examChartError.value = false
  try {
    const [trendRes, radarRes] = await Promise.allSettled([
      request.get('/exam/trend'),
      request.get('/exam/radar')
    ])
    const trendOk = trendRes.status === 'fulfilled' && trendRes.value?.code === '200'
    const radarOk = radarRes.status === 'fulfilled' && radarRes.value?.code === '200'

    examTrend.value = trendOk ? normalizeTrendData(trendRes.value.data || []) : []
    examRadar.value = radarOk ? normalizeRadarData(radarRes.value.data || null) : defaultRadarData()
    examChartError.value = !trendOk && !radarOk
  } finally {
    examChartLoading.value = false
    await nextTick()
    renderExamTrend()
    renderExamRadar()
    handleResize()
  }
}

const renderExamTrend = () => {
  if (!trendRef.value || examTrend.value.length === 0) return
  if (!trendChart.value) trendChart.value = echarts.init(trendRef.value)
  const xData = examTrend.value.map((i, idx) => i.label || `第${idx + 1}次考试`)
  const myData = examTrend.value.map(i => i.myScore)
  const avgData = examTrend.value.map(i => i.avgScore)
  trendChart.value.setOption({
    color: ['#409EFF', '#67C23A'],
    tooltip: {
      trigger: 'axis',
      formatter: (params) => {
        const lines = [params?.[0]?.axisValueLabel || '-']
        params.forEach(p => {
          const v = p.value === null || p.value === undefined ? '-' : Number(p.value).toFixed(2)
          lines.push(`${p.marker}${p.seriesName}：${v}`)
        })
        return lines.join('<br/>')
      }
    },
    grid: { left: 40, right: 20, top: 20, bottom: 70 },
    legend: { data: ['我的得分', '班级平均'] },
    xAxis: { type: 'category', data: xData, axisLabel: { rotate: 30 } },
    yAxis: { type: 'value' },
    dataZoom: [{ type: 'inside' }, { type: 'slider', height: 18 }],
    series: [
      { name: '我的得分', type: 'line', smooth: true, data: myData, connectNulls: true },
      { name: '班级平均', type: 'line', smooth: true, data: avgData }
    ]
  })
}

const renderExamRadar = () => {
  if (!radarRef.value || !examRadar.value) return
  if (!radarChart.value) radarChart.value = echarts.init(radarRef.value)
  const dims = examRadar.value.dimensions || []
  const indicators = dims.map(name => ({ name, max: 100 }))
  radarChart.value.setOption({
    color: ['#409EFF', '#E6A23C'],
    tooltip: { formatter: params => `${params.name}<br/>${params.marker}${params.seriesName}: ${params.value.map(v => Number(v).toFixed(2)).join(', ')}` },
    legend: { data: ['个人得分率', '班级平均得分率'] },
    radar: { indicator: indicators },
    series: [{
      type: 'radar',
      data: [
        { name: '个人得分率', value: examRadar.value.myRates || [] },
        { name: '班级平均得分率', value: examRadar.value.classRates || [] }
      ]
    }]
  })
}

const joinClass = () => {
  if (!classCode.value) {
    ElMessage.warning('请输入班级码')
    return
  }
  request.post('/classes/join', { code: classCode.value }).then(res => {
    if (res.code === '200') {
      ElMessage.success('加入成功')
      loadMyClass()
    }
  })
}

const quitClass = () => {
  ElMessageBox.confirm('确定退出当前班级吗？退出后可加入其他班级。', '提示', { type: 'warning' }).then(() => {
    request.post('/classes/quit', {}).then(res => {
      if (res.code === '200') {
        ElMessage.success('退出成功')
        loadMyClass()
      }
    })
  })
}

const viewExamDetail = (row) => {
  router.push(`/exam/${row.examId}/result`)
}

const viewPracticeDetail = (row) => {
  router.push(`/practice/${row.practiceId}/result`)
}

const openRankDrawer = () => {
  rankDrawerVisible.value = true
}

const handleRankOpen = () => {
  trackEvent('class_practice_rank_open', { type: rankType.value })
  loadRank()
}

const loadRank = async () => {
  rankLoading.value = true
  rankError.value = false
  try {
    const res = await request.get('/practice/rank', { params: { type: rankType.value } })
    rankList.value = res.data || []
  } catch (e) {
    rankError.value = true
  } finally {
    rankLoading.value = false
  }
}

const rankRowClassName = ({ row }) => {
  const user = JSON.parse(sessionStorage.getItem('user') || '{}')
  if (row.userId && user.id && String(row.userId) === String(user.id)) {
    return 'current-user-row'
  }
  return ''
}

const formatTime = (val) => {
  if (!val) return '-'
  return new Date(val).toLocaleString()
}

const formatRange = (start, end) => {
  if (!start || !end) return '-'
  return `${formatTime(start)} ~ ${formatTime(end)}`
}

const formatPercent = (val) => {
  if (val === null || val === undefined) return '-'
  return `${Number(val).toFixed(1)}%`
}

const formatDuration = (seconds) => {
  if (seconds === null || seconds === undefined) return '-'
  const s = Number(seconds)
  if (Number.isNaN(s) || s < 0) return '-'
  const m = Math.floor(s / 60)
  const r = s % 60
  if (m <= 0) return `${r}s`
  return `${m}m${r}s`
}

const normalizeTrendData = (rows) => {
  if (!Array.isArray(rows)) return []
  return rows.map((item, idx) => {
    const rawTime = item.examTime || item.submitTime || item.endTime || item.startTime || null
    return {
      ...item,
      examTime: rawTime,
      label: rawTime ? formatTime(rawTime) : (item.examName || `第${idx + 1}次考试`),
      myScore: item.myScore === null || item.myScore === undefined ? null : Number(item.myScore),
      avgScore: item.avgScore === null || item.avgScore === undefined ? 0 : Number(item.avgScore)
    }
  })
}

const defaultRadarData = () => ({
  dimensions: ['单选', '多选', '判断', '简答', '综合'],
  myRates: [0, 0, 0, 0, 0],
  classRates: [0, 0, 0, 0, 0]
})

const normalizeRadarData = (data) => {
  if (!data || !Array.isArray(data.dimensions)) return defaultRadarData()
  return {
    dimensions: data.dimensions,
    myRates: Array.isArray(data.myRates) ? data.myRates.map(v => Number(v || 0)) : [0, 0, 0, 0, 0],
    classRates: Array.isArray(data.classRates) ? data.classRates.map(v => Number(v || 0)) : [0, 0, 0, 0, 0]
  }
}

const handleResize = () => {
  trendChart.value?.resize()
  radarChart.value?.resize()
}

watch(examChartTab, async () => {
  await nextTick()
  renderExamTrend()
  renderExamRadar()
  handleResize()
})

watch(examViewMode, async (val) => {
  if (val !== 'chart') return
  await nextTick()
  renderExamTrend()
  renderExamRadar()
  handleResize()
})

onMounted(() => {
  loadMyClass()
  window.addEventListener('resize', handleResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleResize)
  trendChart.value?.dispose()
  radarChart.value?.dispose()
})
</script>

<style scoped>
.my-class {
  max-width: 1200px;
  margin: 20px auto;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.record-card {
  margin-top: 16px;
}
.chart {
  height: 260px;
}
.chart-large {
  height: 360px;
}
.chart-view {
  padding-top: 6px;
}
:deep(.current-user-row) td {
  background: #ecf5ff !important;
}
</style>
