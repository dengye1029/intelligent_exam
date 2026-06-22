<template>
  <div class="class-detail">
    <el-page-header @back="$router.back()" content="班级详情" />
    
    <el-card class="info-card">
      <template #header>
        <div class="card-header">
          <span>{{ classInfo.name }}</span>
          <el-button type="danger" size="small" @click="quitClass" v-if="classInfo.role === 'co-manager'">退出班级</el-button>
        </div>
      </template>
      <div class="info-content">
        <el-descriptions :column="3" border>
          <el-descriptions-item label="班级码">{{ classInfo.code }}</el-descriptions-item>
          <el-descriptions-item label="学生人数">{{ classInfo.studentCount }}</el-descriptions-item>
          <el-descriptions-item label="创建时间">{{ formatDate(classInfo.createdAt) }}</el-descriptions-item>
        </el-descriptions>
      </div>
    </el-card>

    <el-card class="student-list">
      <div class="filter-bar">
        <el-input v-model="searchName" placeholder="搜索学生姓名" style="width: 200px" @keyup.enter="loadDetail" />
        <el-button @click="loadDetail">搜索</el-button>
      </div>

      <el-alert
        v-if="errorMessage"
        :title="errorMessage"
        type="error"
        show-icon
        style="margin-bottom: 12px"
        :closable="false"
      />
      <el-table :data="students" stripe border v-loading="loading">
        <el-table-column prop="name" label="姓名" />
        <el-table-column prop="username" label="学号/账号" />
        <el-table-column prop="phone" label="电话" />
        <el-table-column prop="avgScore" label="平均分" sortable />
        <el-table-column prop="practiceRate" label="练习完成率" sortable />
        <el-table-column label="操作" width="180" fixed="right">
          <template #default="scope">
            <el-button size="small" type="primary" @click="openExamDetail(scope.row)">查看每次考试详情</el-button>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        style="margin-top: 20px; justify-content: flex-end"
        @current-change="loadDetail"
      />
    </el-card>

    <el-dialog v-model="examDialogVisible" :title="dialogTitle" width="820px">
      <el-alert
        v-if="examDialogError"
        title="考试详情加载失败，请重试"
        type="error"
        show-icon
        :closable="false"
        style="margin-bottom: 12px"
      />
      <el-table :data="examRecords" border stripe v-loading="examDialogLoading">
        <el-table-column prop="examName" label="考试名称" min-width="220" />
        <el-table-column prop="examTime" label="考试时间" width="200">
          <template #default="scope">
            {{ formatDateTime(scope.row.examTime) }}
          </template>
        </el-table-column>
        <el-table-column prop="score" label="得分" width="100" />
        <el-table-column prop="rank" label="班级排名" width="100">
          <template #default="scope">
            {{ scope.row.rank || '-' }}
          </template>
        </el-table-column>
      </el-table>
      <el-pagination
        v-model:current-page="examDialogPage"
        v-model:page-size="examDialogPageSize"
        :total="examDialogTotal"
        layout="total, prev, pager, next"
        style="margin-top: 14px; justify-content: flex-end"
        @current-change="loadStudentExamRecords"
      />
      <template #footer>
        <el-button @click="examDialogVisible = false">返回班级管理</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import request from '@/utils/request'
import { ElMessage, ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const classId = route.params.id

const classInfo = ref({})
const students = ref([])
const loading = ref(false)
const errorMessage = ref('')
const searchName = ref('')
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

const examDialogVisible = ref(false)
const examDialogLoading = ref(false)
const examDialogError = ref(false)
const examDialogStudent = ref(null)
const examDialogPage = ref(1)
const examDialogPageSize = ref(10)
const examDialogTotal = ref(0)
const examRecords = ref([])
const dialogTitle = ref('学生考试详情')

const loadDetail = () => {
  loading.value = true
  errorMessage.value = ''
  request.get(`/classes/${classId}`, {
    params: {
      page: currentPage.value,
      pageSize: pageSize.value,
      name: searchName.value
    }
  }).then(res => {
    if (res.code === '200') {
      classInfo.value = res.data.classInfo
      students.value = res.data.students.records
      total.value = res.data.students.total
    }
  }).catch(() => {
    errorMessage.value = '班级学生数据加载失败，请稍后重试'
  }).finally(() => loading.value = false)
}

const quitClass = () => {
  ElMessageBox.confirm('确定退出该班级的协管吗？', '提示', { type: 'warning' }).then(() => {
    request.post('/classes/quit', { classId: classId }).then(res => {
      if (res.code === '200') {
        ElMessage.success('退出成功')
        router.push('/classes')
      }
    })
  })
}

const formatDate = (date) => {
    if(!date) return ''
    return new Date(date).toLocaleDateString()
}

const formatDateTime = (date) => {
  if (!date) return '-'
  return new Date(date).toLocaleString()
}

const openExamDetail = (student) => {
  examDialogStudent.value = student
  dialogTitle.value = `${student.name || student.username} - 历史考试记录`
  examDialogPage.value = 1
  examDialogVisible.value = true
  loadStudentExamRecords()
}

const loadStudentExamRecords = () => {
  if (!examDialogStudent.value) return
  examDialogLoading.value = true
  examDialogError.value = false
  request.get(`/classes/${classId}/students/${examDialogStudent.value.id}/exam-records`, {
    params: {
      page: examDialogPage.value,
      pageSize: examDialogPageSize.value
    }
  }).then(res => {
    if (res.code === '200') {
      examRecords.value = res.data.records || []
      examDialogTotal.value = res.data.total || 0
    }
  }).catch(() => {
    examDialogError.value = true
  }).finally(() => {
    examDialogLoading.value = false
  })
}

onMounted(() => {
  loadDetail()
})
</script>

<style scoped>
.info-card {
  margin-top: 20px;
  margin-bottom: 20px;
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.filter-bar {
  margin-bottom: 20px;
}
</style>
