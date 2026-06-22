<template>
  <div class="student-home">
    <section class="welcome-panel">
      <div>
        <h1>欢迎回来，{{ userName }}</h1>
        <p>今天也一起稳步提升，按计划完成学习任务。</p>
      </div>
      <div class="welcome-badges">
        <span>连续学习 {{ streakDays }} 天</span>
      </div>
    </section>

    <section class="main-grid">
      <el-card class="panel quick-panel" shadow="hover">
        <template #header>
          <div class="panel-header">
            <span>快捷入口</span>
          </div>
        </template>
        <div class="quick-grid">
          <button
            v-for="entry in quickEntries"
            :key="entry.title"
            class="quick-card"
            type="button"
            @click="handleQuickEntry(entry)"
          >
            <strong>{{ entry.title }}</strong>
            <p>{{ entry.desc }}</p>
            <span>{{ entry.action }}</span>
          </button>
        </div>
      </el-card>

      <el-card class="panel recent-panel" shadow="hover">
        <template #header>
          <div class="panel-header">
            <span>最近练习/测试</span>
            <el-radio-group v-model="recentType" size="small">
              <el-radio-button label="练习" value="练习" />
              <el-radio-button label="测试" value="测试" />
            </el-radio-group>
          </div>
        </template>
        <div v-if="recentList.length" class="recent-list">
          <button
            v-for="item in recentList"
            :key="item.id"
            class="recent-item"
            type="button"
            @click="openRecent(item)"
          >
            <div>
              <h3>{{ item.title }}</h3>
              <p>{{ item.time }} · {{ item.extra }}</p>
            </div>
            <el-tag :type="item.statusType" effect="plain">{{ item.statusText }}</el-tag>
          </button>
          <div v-if="recentHasMore" class="load-more-wrap">
            <el-button link type="primary" :loading="recentLoading" @click="loadMoreRecent">查看更多</el-button>
          </div>
        </div>
        <el-empty v-else description="暂无最近记录" />
      </el-card>

      <el-card class="panel dashboard-panel" shadow="hover">
        <template #header>
          <div class="panel-header">
            <span>学习进度仪表盘</span>
          </div>
        </template>
        <div class="dashboard-grid">
          <div class="metric-card">
            <h3>连续学习 {{ streakDays }} 天</h3>
            <p>坚持就是胜利</p>
          </div>
          <div class="metric-card">
            <h3>{{ avgAccuracy }}%</h3>
            <p>本周练习正确率</p>
          </div>
          <div class="metric-card">
            <h3>{{ studyMinutes }}</h3>
            <p>本周学习时长（分钟）</p>
          </div>
        </div>
      </el-card>
    </section>

    <el-dialog
      v-model="learningStatsVisible"
      title="学习统计趋势"
      width="78%"
      top="6vh"
      destroy-on-close
      class="learning-stats-dialog"
      @opened="handleStatsDialogOpened"
      @closed="handleStatsDialogClosed"
    >
      <div v-if="learningStatsError">
        <el-result icon="error" title="加载失败" sub-title="未能获取学习统计数据，请稍后重试">
          <template #extra>
            <el-button type="primary" @click="loadLearningStats">重新加载</el-button>
          </template>
        </el-result>
      </div>
      <el-empty
        v-else-if="!learningStatsLoading && learningStatsData.length === 0"
        description="暂无历史考试数据，完成首次考试后即可查看趋势"
      />
      <div v-else class="stats-chart-wrap" v-loading="learningStatsLoading">
        <div ref="learningStatsChartRef" class="learning-stats-chart"></div>
      </div>
    </el-dialog>
  </div>
</template>

<script setup>
import { computed, nextTick, onBeforeUnmount, onMounted, reactive, ref, shallowRef, watch } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import * as echarts from 'echarts'
import request from '@/utils/request'

const router = useRouter()
const user = JSON.parse(sessionStorage.getItem('user') || '{}')
const userName = computed(() => user.name || '同学')

const streakDays = ref(0)
const avgAccuracy = ref(0)
const studyMinutes = ref(0)

const loadDashboardStats = async () => {
  try {
    const res = await request.get('/dashboard/stats')
    if (res.code === '200') {
      const data = res.data || {}
      streakDays.value = data.consecutiveStudyDays || 0
      avgAccuracy.value = data.weeklyPracticeAccuracy || 0
      studyMinutes.value = data.weeklyStudyMinutes || 0
    }
  } catch (e) {
    console.error(e)
  }
}

const quickEntries = ref([
  { key: 'practice', title: '开始练习', desc: '从题库中快速开始一次练习', action: '立即前往', path: '/practices' },
  { key: 'exam', title: '参加测试', desc: '查看并进入待参与的测试', action: '查看测试', path: '/exams' },
  { key: 'class', title: '我的班级', desc: '跟踪班级学习与个人排名', action: '查看班级', path: '/my-class' },
  { key: 'stats', title: '学习统计', desc: '查看阶段成绩与趋势变化', action: '进入统计', path: '/stats' }
])

const recentType = ref('练习')
const recentList = ref([])
const recentLoading = ref(false)
const recentTotal = ref(0)
const recentPage = ref(1)
const recentHasMore = computed(() => recentList.value.length < recentTotal.value)

const loadRecentRecords = async () => {
  recentLoading.value = true
  try {
    const isPractice = recentType.value === '练习'
    const url = isPractice ? '/practices/my' : '/exam/recent'
    const res = await request.get(url, {
      params: {
        page: recentPage.value,
        pageSize: 4
      }
    })
    
    if (res.code === '200') {
      const records = res.data?.records || []
      const total = res.data?.total || 0
      
      const formattedRecords = await Promise.all(records.map(async item => {
        if (isPractice) {
          // Practice formatting
          let title = item.mode === 'random' ? '随机练习' : 
                     item.mode === 'wrong' ? '错题练习' : '专项练习'
          
          if (item.mode === 'special' && item.knowledgePointIds) {
            // Fetch KP names if not present (assuming backend might need enhancement or separate call)
            // For now, if backend doesn't provide KP names in list, we might show "专项练习" or need extra call
            // Optimization: Backend should ideally provide kpNames. 
            // If item.kpNames exists: title += ` - ${item.kpNames.join(',')}`
            // Assuming we need to implement or mock KP fetching if backend missing
          }
          
          return {
            id: item.id,
            title: title,
            time: formatTimeLabel(item.createdAt),
            extra: `开始于 ${formatTimeLabel(item.createdAt)}`, // Placeholder
            statusText: '查看结果',
            statusType: 'success',
            route: `/practice/${item.id}/result`,
            raw: item
          }
        } else {
          // Exam formatting
          // Need to handle "Not Started", "Ongoing", "Ended"
          const now = new Date()
          const start = new Date(item.startTime)
          const end = new Date(item.endTime)
          let status = item.status
          let type = ''
          
          if (status === '未开始') {
            type = 'info'
          } else if (status === '进行中') {
            type = 'primary'
          } else if (status === '已结束') {
            type = 'danger'
          } else if (status === '已完成') {
            type = 'success'
          } else {
            type = 'info'
          }
          
          return {
            id: item.examId,
            title: item.examName,
            time: `${formatTimeLabel(item.startTime)} - ${formatTimeLabel(item.endTime)}`,
            extra: item.score != null ? `得分: ${item.score}` : `时长 ${Math.round((end - start) / 60000)} 分钟`,
            statusText: status,
            statusType: type,
            route: `/exam/${item.examId}`,
            raw: item
          }
        }
      }))
      
      if (recentPage.value === 1) {
        recentList.value = formattedRecords
      } else {
        recentList.value.push(...formattedRecords)
      }
      recentTotal.value = total
    }
  } catch (e) {
    console.error(e)
  } finally {
    recentLoading.value = false
  }
}

watch(recentType, () => {
  recentPage.value = 1
  recentList.value = []
  loadRecentRecords()
})

const loadMoreRecent = () => {
  recentPage.value++
  loadRecentRecords()
}

const learningStatsVisible = ref(false)
const learningStatsLoading = ref(false)
const learningStatsError = ref(false)
const learningStatsData = ref([])
const learningStatsChartRef = ref(null)
const learningStatsChart = shallowRef(null)

const normalizePercent = (score, totalScore) => {
  const sourceScore = Number(score) || 0
  const sourceTotal = Number(totalScore) || 0
  if (sourceTotal <= 0) return 0
  return Number(((sourceScore / sourceTotal) * 100).toFixed(1))
}

const formatFullDate = (value) => {
  if (!value) return '-'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return '-'
  const year = date.getFullYear()
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${year}-${month}-${day}`
}

const formatTimeLabel = (value) => {
  if (!value) return '-'
  const date = new Date(value)
  if (Number.isNaN(date.getTime())) return '-'
  const month = String(date.getMonth() + 1).padStart(2, '0')
  const day = String(date.getDate()).padStart(2, '0')
  return `${month}-${day}`
}

const toTimestamp = (value) => {
  if (!value) return 0
  const date = new Date(value)
  return Number.isNaN(date.getTime()) ? 0 : date.getTime()
}

const renderLearningStatsChart = () => {
  if (!learningStatsChartRef.value || learningStatsData.value.length === 0) return
  if (!learningStatsChart.value) {
    learningStatsChart.value = echarts.init(learningStatsChartRef.value)
  }
  const xData = learningStatsData.value.map(item => item.timeLabel)
  const chartData = learningStatsData.value.map(item => ({
    value: item.accuracy,
    rank: item.rank,
    examName: item.examName,
    scoreText: item.scoreText,
    fullTime: item.fullTime
  }))

  learningStatsChart.value.setOption({
    color: ['#1890ff'],
    tooltip: {
      trigger: 'item',
      formatter: (params) => {
        const data = params?.data || {}
        const rankText = data.rank ? `第${data.rank}名` : '暂无排名'
        return [
          `<strong>${data.examName || '-'}</strong>`,
          `时间：${data.fullTime || '-'}`,
          `正确率：${Number(data.value || 0).toFixed(1)}%`,
          `班级排名：${rankText}`,
          `得分：${data.scoreText || '-'}`
        ].join('<br/>')
      }
    },
    grid: { left: 50, right: 24, top: 24, bottom: 52 },
    xAxis: {
      type: 'category',
      data: xData,
      boundaryGap: false,
      axisLabel: { color: '#3d5f88' }
    },
    yAxis: {
      type: 'value',
      min: 0,
      max: 100,
      interval: 20,
      axisLabel: { formatter: '{value}%', color: '#3d5f88' },
      splitLine: { lineStyle: { color: '#e6f0ff' } }
    },
    series: [
      {
        name: '正确率',
        type: 'line',
        smooth: true,
        symbol: 'circle',
        symbolSize: 10,
        emphasis: {
          focus: 'series',
          scale: true
        },
        lineStyle: { width: 3 },
        areaStyle: {
          color: {
            type: 'linear',
            x: 0,
            y: 0,
            x2: 0,
            y2: 1,
            colorStops: [
              { offset: 0, color: 'rgba(24, 144, 255, 0.26)' },
              { offset: 1, color: 'rgba(24, 144, 255, 0.03)' }
            ]
          }
        },
        label: {
          show: true,
          position: 'top',
          color: '#1c4c86',
          fontSize: 11,
          formatter: (params) => {
            const rankText = params?.data?.rank ? `第${params.data.rank}名` : '暂无排名'
            return `${Number(params?.value || 0).toFixed(1)}%\n${rankText}`
          }
        },
        data: chartData
      }
    ]
  }, true)
}

const handleStatsResize = () => {
  learningStatsChart.value?.resize()
}

const loadLearningStats = async () => {
  if (!user.id) {
    learningStatsError.value = true
    ElMessage.error('未读取到当前学生信息，请重新登录后重试')
    return
  }
  learningStatsLoading.value = true
  learningStatsError.value = false
  try {
    const [examRes, rankRes] = await Promise.all([
      request.get('/exam/records', { params: { page: 1, pageSize: 200 } }),
      request.get('/exam/record-ranks')
    ])
    if (examRes.code !== '200' || rankRes.code !== '200') {
      throw new Error('统计数据加载失败')
    }

    const examRecords = examRes.data?.records || []
    const rankRecords = rankRes.data || []
    const rankMap = new Map(rankRecords.map(item => [item.examId, item.rank]))
    learningStatsData.value = examRecords
      .map(item => {
        const eventTime = item.startTime || item.submitTime || item.endTime
        return {
          examId: item.examId,
          examName: item.examName || '未命名考试',
          accuracy: normalizePercent(item.score, item.totalScore),
          rank: rankMap.get(item.examId) ?? null,
          scoreText: `${Number(item.score) || 0} / ${Number(item.totalScore) || 0}`,
          timeLabel: formatTimeLabel(eventTime),
          fullTime: eventTime ? formatFullDate(eventTime) : '-',
          sortTime: toTimestamp(eventTime)
        }
      })
      .sort((a, b) => a.sortTime - b.sortTime)

    await nextTick()
    renderLearningStatsChart()
    handleStatsResize()
  } catch (e) {
    learningStatsError.value = true
    learningStatsData.value = []
  } finally {
    learningStatsLoading.value = false
  }
}

const handleStatsDialogOpened = async () => {
  if (learningStatsData.value.length === 0 && !learningStatsLoading.value) {
    await loadLearningStats()
  } else {
    await nextTick()
    renderLearningStatsChart()
    handleStatsResize()
  }
}

const handleStatsDialogClosed = () => {
  learningStatsChart.value?.dispose()
  learningStatsChart.value = null
}

const openRecent = (item) => {
  router.push(item.route)
}

const handleQuickEntry = async (entry) => {
  if (entry.key !== 'stats') {
    router.push(entry.path)
    return
  }
  learningStatsVisible.value = true
}

onMounted(() => {
  loadRecentRecords()
  loadDashboardStats()
  window.addEventListener('resize', handleStatsResize)
})

onBeforeUnmount(() => {
  window.removeEventListener('resize', handleStatsResize)
  learningStatsChart.value?.dispose()
  learningStatsChart.value = null
})
</script>

<style scoped>
.student-home {
  min-height: 100%;
  padding: 18px;
  background: linear-gradient(180deg, #f0f5ff 0%, #ffffff 42%);
  color: #1f2d3d;
  font-family: 'PingFang SC', 'Hiragino Sans GB', 'Microsoft YaHei', sans-serif;
}

.welcome-panel {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 16px;
  padding: 20px;
  border-radius: 14px;
  background: #ffffff;
  box-shadow: 0 6px 20px rgba(24, 144, 255, 0.08);
}

.welcome-panel h1 {
  margin: 0;
  font-size: 28px;
  color: #1890ff;
}

.welcome-panel p {
  margin: 8px 0 0;
  color: #54708b;
}

.welcome-badges {
  display: flex;
  gap: 10px;
  flex-wrap: wrap;
}

.welcome-badges span {
  padding: 8px 12px;
  border-radius: 999px;
  background: #f0f5ff;
  color: #1863b4;
  font-size: 13px;
}

.main-grid {
  display: grid;
  grid-template-columns: repeat(12, minmax(0, 1fr));
  gap: 16px;
}

.panel {
  border: 1px solid #e4ecff;
  border-radius: 14px;
}

.quick-panel {
  grid-column: span 12;
}

.recent-panel {
  grid-column: span 8;
}

.dashboard-panel {
  grid-column: span 4;
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  font-weight: 600;
  color: #1b4b87;
}

.quick-grid {
  display: grid;
  grid-template-columns: repeat(4, minmax(0, 1fr));
  gap: 12px;
}

.quick-card {
  padding: 16px;
  text-align: left;
  border: 1px solid #d8e9ff;
  border-radius: 12px;
  background: #f0f5ff;
  cursor: pointer;
  transition: transform 0.2s ease, box-shadow 0.2s ease;
}

.quick-card:hover {
  transform: translateY(-3px);
  box-shadow: 0 10px 20px rgba(24, 144, 255, 0.15);
}

.quick-card strong {
  display: block;
  font-size: 16px;
  color: #114d93;
}

.quick-card p {
  margin: 8px 0 10px;
  color: #3f6f9d;
  line-height: 1.5;
}

.quick-card span {
  color: #1890ff;
  font-weight: 600;
}

.recent-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.recent-item {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 12px 14px;
  border: 1px solid #e5efff;
  border-radius: 10px;
  background: #ffffff;
}

.recent-item {
  width: 100%;
  text-align: left;
  cursor: pointer;
  transition: border-color 0.2s ease, box-shadow 0.2s ease;
}

.recent-item:hover {
  border-color: #1890ff;
  box-shadow: 0 8px 16px rgba(24, 144, 255, 0.1);
}

.recent-item h3 {
  margin: 0;
  font-size: 15px;
  color: #1f4268;
}

.recent-item p {
  margin: 6px 0 0;
  color: #6183a7;
  font-size: 13px;
}

.dashboard-grid {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.metric-card {
  padding: 14px;
  border-radius: 12px;
  background: #f7fbff;
  border: 1px solid #e4ecff;
  text-align: center;
}

.metric-card h3 {
  margin: 0;
  color: #1558a6;
  font-size: 26px;
}

.metric-card p {
  margin: 8px 0;
  color: #4e7299;
}

.load-more-wrap {
  text-align: center;
  padding-top: 8px;
}
.stats-chart-wrap {
  min-height: 420px;
}

.learning-stats-chart {
  height: 420px;
}

:deep(.learning-stats-dialog .el-dialog__body) {
  padding-top: 10px;
}

@media (max-width: 1440px) {
  .student-home {
    padding: 14px;
  }

  .quick-grid {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }

  .recent-panel,
  .dashboard-panel {
    grid-column: span 12;
  }

  .dashboard-grid {
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
  }

  .learning-stats-chart {
    height: 380px;
  }
}

@media (max-width: 768px) {
  .student-home {
    padding: 10px;
  }

  .welcome-panel {
    flex-direction: column;
    align-items: flex-start;
  }

  .welcome-panel h1 {
    font-size: 22px;
  }

  .quick-grid,
  .dashboard-grid {
    grid-template-columns: 1fr;
  }

  .recent-item {
    flex-direction: column;
    align-items: flex-start;
  }

  .stats-chart-wrap,
  .learning-stats-chart {
    min-height: 300px;
    height: 300px;
  }
}
</style>
