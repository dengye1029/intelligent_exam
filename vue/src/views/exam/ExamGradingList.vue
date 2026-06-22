<template>
  <div>
    <el-page-header title="返回" content="批改试卷" @back="goExamManage" />
    <el-card style="margin-top: 20px">
      <el-table :data="records" border stripe v-loading="loading">
        <el-table-column prop="recordId" label="答卷ID" width="100" />
        <el-table-column prop="studentName" label="学生姓名" min-width="160" />
        <el-table-column prop="submitTime" label="提交时间" min-width="200">
          <template #default="scope">
            {{ formatTime(scope.row.submitTime) }}
          </template>
        </el-table-column>
        <el-table-column prop="status" label="状态" width="120">
          <template #default="scope">
            <el-tag type="warning" v-if="scope.row.status === 1">待批改</el-tag>
            <el-tag type="success" v-else-if="scope.row.status === 2">已批改</el-tag>
            <el-tag v-else>未知</el-tag>
          </template>
        </el-table-column>
        <el-table-column label="操作" width="140" fixed="right">
          <template #default="scope">
            <el-button type="primary" size="small" @click="goDetail(scope.row)" :disabled="scope.row.status !== 1">进入批改</el-button>
          </template>
        </el-table-column>
      </el-table>
      <el-empty v-if="!loading && records.length === 0" description="暂无待批改试卷" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import request from '@/utils/request'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const records = ref([])

const loadRecords = () => {
  loading.value = true
  request.get(`/exams/${route.params.id}/grading/records`).then(res => {
    if (res.code === '200') {
      records.value = res.data || []
    } else {
      ElMessage.error(res.msg || '加载失败')
    }
  }).finally(() => {
    loading.value = false
  })
}

const goDetail = (row) => {
  router.push(`/exams/${route.params.id}/grading/${row.recordId}`)
}

const goExamManage = () => {
  router.push('/exams')
}

const formatTime = (val) => {
  if (!val) return '-'
  return new Date(val).toLocaleString()
}

onMounted(() => {
  loadRecords()
})
</script>
