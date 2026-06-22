<template>
  <div>
    <el-card>
      <template #header>
        <div class="header">
          <span>试卷管理</span>
          <el-button type="primary" @click="$router.push('/papers/create')">新建试卷</el-button>
        </div>
      </template>

      <div class="filter-bar">
        <el-input v-model="searchQuery" placeholder="搜索试卷名称" style="width: 200px; margin-right: 10px;" @keyup.enter="loadPapers" />
        <el-button @click="loadPapers">搜索</el-button>
      </div>

      <el-table :data="papers" border stripe style="margin-top: 20px" v-loading="loading">
        <el-table-column prop="id" label="ID" width="70" />
        <el-table-column prop="name" label="试卷名称" min-width="200" />
        <el-table-column prop="course" label="科目" width="120" />
        <el-table-column prop="totalScore" label="总分" width="80" />
        <el-table-column prop="durationMinutes" label="时长(分)" width="100" />
        <el-table-column prop="status" label="状态" width="100">
          <template #default="scope">
            <el-tag :type="getStatusType(scope.row.status)">{{ getStatusText(scope.row.status) }}</el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="version" label="版本" width="70" />
        <el-table-column prop="updatedAt" label="更新时间" width="160">
            <template #default="scope">{{ formatTime(scope.row.updatedAt) }}</template>
        </el-table-column>
        <el-table-column label="操作" width="300" fixed="right">
          <template #default="scope">
            <el-button size="small" @click="$router.push(`/papers/edit/${scope.row.id}`)" :disabled="scope.row.status === 2">编辑</el-button>
            <el-button size="small" @click="$router.push(`/papers/preview/${scope.row.id}`)">预览</el-button>
            <el-dropdown style="margin-left: 10px" @command="(cmd) => handleCommand(cmd, scope.row)">
                <el-button size="small">
                    更多<el-icon class="el-icon--right"><arrow-down /></el-icon>
                </el-button>
                <template #dropdown>
                    <el-dropdown-menu>
                        <el-dropdown-item command="publish" v-if="scope.row.status === 0">发布</el-dropdown-item>
                        <el-dropdown-item command="archive" v-if="scope.row.status === 1">归档</el-dropdown-item>
                        <el-dropdown-item command="copy">复制</el-dropdown-item>
                        <el-dropdown-item command="delete" divided style="color: red" v-if="scope.row.status !== 1">删除</el-dropdown-item>
                    </el-dropdown-menu>
                </template>
            </el-dropdown>
          </template>
        </el-table-column>
      </el-table>

      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :total="total"
        layout="total, prev, pager, next"
        style="margin-top: 20px; justify-content: flex-end"
        @current-change="loadPapers"
      />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import request from '@/utils/request'
import { ElMessage, ElMessageBox } from 'element-plus'
import { ArrowDown } from '@element-plus/icons-vue'

const papers = ref([])
const loading = ref(false)
const searchQuery = ref('')
const currentPage = ref(1)
const pageSize = ref(10)
const total = ref(0)

const loadPapers = () => {
  loading.value = true
  request.get('/papers', {
    params: {
      page: currentPage.value,
      pageSize: pageSize.value,
      name: searchQuery.value
    }
  }).then(res => {
    papers.value = res.data.records
    total.value = res.data.total
  }).finally(() => {
    loading.value = false
  })
}

const getStatusText = (status) => {
    const map = { 0: '草稿', 1: '已发布', 2: '已归档' }
    return map[status] || '未知'
}

const getStatusType = (status) => {
    const map = { 0: 'info', 1: 'success', 2: 'warning' }
    return map[status] || ''
}

const formatTime = (val) => {
  if (!val) return '-'
  const d = new Date(val)
  return d.toLocaleString()
}

const handleCommand = (cmd, row) => {
    switch (cmd) {
        case 'publish':
            confirmAction('确定发布该试卷吗？发布后不可随意删除。', () => {
                request.post(`/papers/${row.id}/publish`).then(refresh)
            })
            break
        case 'archive':
            confirmAction('确定归档该试卷吗？', () => {
                request.post(`/papers/${row.id}/archive`).then(refresh)
            })
            break
        case 'copy':
            request.post(`/papers/${row.id}/copy`).then(res => {
                ElMessage.success('复制成功')
                loadPapers()
            })
            break
        case 'delete':
            confirmAction('确定删除该试卷吗？', () => {
                request.delete(`/papers/${row.id}`).then(refresh)
            })
            break
    }
}

const confirmAction = (msg, action) => {
    ElMessageBox.confirm(msg, '提示', { type: 'warning' }).then(() => {
        action()
    })
}

const refresh = (res) => {
    if (res && res.code === '200') {
        ElMessage.success('操作成功')
    } else if (res && res.code !== '200') {
        // handled by interceptor usually
    } else {
        ElMessage.success('操作成功')
    }
    loadPapers()
}

onMounted(() => {
  loadPapers()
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
