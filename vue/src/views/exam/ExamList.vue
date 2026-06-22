<template>
  <div>
    <el-card>
      <template #header>
        <div class="header">
          <span>考试管理</span>
          <el-button type="primary" @click="$router.push('/exams/create')" v-if="isTeacher">新建考试</el-button>
        </div>
      </template>

      <div class="filter-bar">
        <el-input v-model="searchQuery" placeholder="搜索考试名称" style="width: 200px; margin-right: 10px;" @keyup.enter="loadExams" />
        <el-button @click="loadExams">搜索</el-button>
      </div>

      <el-table :data="exams" border stripe style="margin-top: 20px" v-loading="loading">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="name" label="考试名称" min-width="200" />
        <el-table-column prop="targetClass" label="参与班级" width="150" />
        <el-table-column prop="startTime" label="开始时间" width="160">
            <template #default="scope">{{ formatTime(scope.row.startTime) }}</template>
        </el-table-column>
        <el-table-column prop="endTime" label="结束时间" width="160">
            <template #default="scope">{{ formatTime(scope.row.endTime) }}</template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row)">{{ getStatusText(scope.row) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="340" fixed="right">
          <template #default="scope">
            <!-- Teacher Actions -->
            <template v-if="isTeacher">
                <el-button size="small" @click="$router.push(`/exams/edit/${scope.row.id}`)" :disabled="scope.row.status !== 0">编辑</el-button>
                <el-button size="small" type="success" @click="publishExam(scope.row)" v-if="scope.row.status === 0">发布</el-button>
                <el-button size="small" type="danger" @click="cancelExam(scope.row)" v-if="scope.row.status === 1">取消考试</el-button>
                <el-button size="small" type="primary" @click="goGrading(scope.row)" v-if="scope.row.needsManualGrading === 1 && scope.row.status !== 0 && scope.row.status !== 3">批改试卷</el-button>
                <el-button size="small" type="warning" @click="$router.push(`/exams/stats/${scope.row.id}`)" v-if="isExamEnded(scope.row)">成绩统计</el-button>
                <el-button size="small" type="danger" @click="deleteExam(scope.row)" v-if="scope.row.status === 0 || scope.row.status === 3">删除</el-button>
            </template>
            <!-- Student Actions -->
            <template v-else>
                <el-button size="small" type="primary" 
                    @click="takeExam(scope.row)" 
                    :disabled="isStudentActionDisabled(scope.row)">
                    {{ getStudentActionText(scope.row) }}
                </el-button>
                <el-button size="small" type="success" 
                    v-if="myExamStatus[scope.row.id] === 2"
                    @click="viewResult(scope.row)">
                    查看成绩
                </el-button>
            </template>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        style="margin-top: 20px; justify-content: flex-end"
        @current-change="loadExams"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted, onBeforeUnmount, computed } from 'vue'
import request from '@/utils/request'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useRouter } from 'vue-router'

const router = useRouter()
const exams = ref([])
const loading = ref(false)
const searchQuery = ref('')
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)
const myExamStatus = ref({})
const refreshTimer = ref(null)

const user = JSON.parse(sessionStorage.getItem('user') || '{}')
const isTeacher = computed(() => user.role === 'teacher' || user.role === 'admin')

const loadExams = () => {
  loading.value = true
  // Fetch my status first if student
  if (!isTeacher.value) {
      request.get('/exams/my-status').then(res => {
          if (res.code === '200') {
              myExamStatus.value = res.data || {}
          }
      })
  }

  request.get('/exams', {
    params: {
      page: currentPage.value,
      pageSize: pageSize.value,
      name: searchQuery.value
    }
  }).then(res => {
    exams.value = res.data.records
    total.value = res.data.total
  }).finally(() => {
    loading.value = false
  })
}

const refreshExamsSilently = () => {
  request.get('/exams', {
    params: {
      page: currentPage.value,
      pageSize: pageSize.value,
      name: searchQuery.value
    }
  }).then(res => {
    exams.value = res.data.records
    total.value = res.data.total
  })
}

const getStudentActionText = (row) => {
    const status = myExamStatus.value[row.id]
    if (status === 1) return '待批改'
    if (status === 2) return '已完成'
    
    // Check if exam is actually open
    if (row.status === 1) {
        const now = new Date()
        const start = new Date(row.startTime)
        const end = new Date(row.endTime)
        if (now < start) return '未开始'
        if (now > end) return '已结束'
    }
    
    return '参加考试'
}

const isStudentActionDisabled = (row) => {
    // 1. Check if user already took it
    if (myExamStatus.value[row.id] !== undefined && myExamStatus.value[row.id] !== null) {
        return true
    }
    
    // 2. Check if exam is published (status 1)
    if (row.status !== 1) return true
    
    // 3. Check time
    const now = new Date()
    const start = new Date(row.startTime)
    const end = new Date(row.endTime)
    
    // Not started yet or ended
    if (now < start || now > end) return true
    
    return false
}

const getStatusText = (row) => {
    // 0: 未开始/草稿 (but published ones might be scheduled)
    // 1: 进行中 (Published)
    // 2: 已结束
    // 3: 已取消
    
    // Check time-based status for published exams
    if (row.status === 1) {
        const now = new Date()
        const start = new Date(row.startTime)
        const end = new Date(row.endTime)
        if (now < start) return '未开始'
        if (now > end) return '已结束'
        return '进行中'
    }

    const map = { 0: '草稿', 1: '进行中', 2: '已结束', 3: '已取消' }
    return map[row.status] || '未知'
}

const getStatusType = (row) => {
    if (row.status === 1) {
        const now = new Date()
        const start = new Date(row.startTime)
        const end = new Date(row.endTime)
        if (now < start) return 'info'
        if (now > end) return 'danger'
        return 'success'
    }

    const map = { 0: 'info', 1: 'success', 2: 'danger', 3: 'info' }
    return map[row.status] || ''
}

const isExamEnded = (row) => {
  if (row.status === 2) return true
  if (row.status === 1) {
    const now = new Date()
    const end = new Date(row.endTime)
    return now > end
  }
  return false
}

const formatTime = (val) => {
  if (!val) return '-'
  const d = new Date(val)
  return d.toLocaleString()
}

const publishExam = (row) => {
    ElMessageBox.confirm('确定发布该考试吗？发布后学生可看到。', '提示', { type: 'warning' }).then(() => {
        request.post(`/exams/${row.id}/publish`).then(res => {
            if (res.code === '200') {
                ElMessage.success('发布成功')
                loadExams()
            }
        })
    })
}

const cancelExam = (row) => {
    ElMessageBox.confirm('确定取消该考试吗？取消后正在答题的学生将被强制退出。', '警告', { type: 'error' }).then(() => {
        request.post(`/exams/${row.id}/cancel`).then(res => {
            if (res.code === '200') {
                ElMessage.success('取消成功')
                loadExams()
            }
        })
    })
}

const deleteExam = (row) => {
    ElMessageBox.confirm('确定删除该考试吗？', '提示', { type: 'warning' }).then(() => {
        request.delete(`/exams/${row.id}`).then(res => {
            if (res.code === '200') {
                ElMessage.success('删除成功')
                loadExams()
            }
        })
    })
}

const takeExam = (row) => {
    router.push(`/exam/${row.id}`)
}

const viewResult = (row) => {
    router.push(`/exam/${row.id}/result`)
}

const goGrading = (row) => {
    router.push(`/exams/${row.id}/grading`)
}

onMounted(() => {
  loadExams()
  if (isTeacher.value) {
    refreshTimer.value = setInterval(() => {
      refreshExamsSilently()
    }, 5000)
  }
})

onBeforeUnmount(() => {
  if (refreshTimer.value) {
    clearInterval(refreshTimer.value)
    refreshTimer.value = null
  }
})
</script>

<style scoped>
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.filter-bar {
    display: flex;
    align-items: center;
}
</style>
