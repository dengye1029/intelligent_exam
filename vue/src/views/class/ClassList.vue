<template>
  <div class="class-list">
    <div class="header">
      <h2>班级管理</h2>
      <div class="actions">
        <el-button type="primary" @click="showCreateDialog = true">新建班级</el-button>
        <el-button type="success" @click="showJoinDialog = true">加入他人班级</el-button>
      </div>
    </div>

    <el-row :gutter="20" v-loading="loading">
      <el-col :span="6" v-for="cls in classes" :key="cls.id">
        <el-card class="class-card" @click="viewDetail(cls.id)">
          <template #header>
            <div class="card-header">
              <span>{{ cls.name }}</span>
              <el-tag size="small">{{ cls.role === 'owner' ? '班主任' : '协管' }}</el-tag>
            </div>
          </template>
          <div class="card-content">
            <p>班级码: <span class="code">{{ cls.code }}</span></p>
            <p>学生人数: {{ cls.studentCount }}</p>
            <p>创建时间: {{ formatDate(cls.createdAt) }}</p>
          </div>
        </el-card>
      </el-col>
    </el-row>
    
    <el-empty v-if="!loading && classes.length === 0" description="暂无班级" />

    <!-- Create Dialog -->
    <el-dialog v-model="showCreateDialog" title="新建班级" width="400px">
      <el-form :model="createForm">
        <el-form-item label="班级名称">
          <el-input v-model="createForm.name" placeholder="请输入班级名称" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showCreateDialog = false">取消</el-button>
        <el-button type="primary" @click="createClass">确定</el-button>
      </template>
    </el-dialog>

    <!-- Join Dialog -->
    <el-dialog v-model="showJoinDialog" title="加入班级" width="400px">
      <el-form :model="joinForm">
        <el-form-item label="班级码">
          <el-input v-model="joinForm.code" placeholder="请输入5位班级码" maxlength="5" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="showJoinDialog = false">取消</el-button>
        <el-button type="primary" @click="joinClass">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import request from '@/utils/request'
import { ElMessage } from 'element-plus'
import { useRouter } from 'vue-router'

const router = useRouter()
const classes = ref([])
const loading = ref(false)
const showCreateDialog = ref(false)
const showJoinDialog = ref(false)

const createForm = reactive({ name: '' })
const joinForm = reactive({ code: '' })

const loadClasses = () => {
  loading.value = true
  request.get('/classes/my').then(res => {
    if (res.code === '200') {
      classes.value = res.data.records || []
    }
  }).finally(() => loading.value = false)
}

const createClass = () => {
  if (!createForm.name) {
    ElMessage.warning('请输入班级名称')
    return
  }
  request.post('/classes', { name: createForm.name }).then(res => {
    if (res.code === '200') {
      ElMessage.success('创建成功，班级码：' + res.data.code)
      showCreateDialog.value = false
      createForm.name = ''
      loadClasses()
    }
  })
}

const joinClass = () => {
  if (!joinForm.code) {
    ElMessage.warning('请输入班级码')
    return
  }
  request.post('/classes/join', { code: joinForm.code }).then(res => {
    if (res.code === '200') {
      ElMessage.success('加入成功')
      showJoinDialog.value = false
      joinForm.code = ''
      loadClasses()
    }
  })
}

const viewDetail = (id) => {
  router.push(`/classes/${id}`)
}

const formatDate = (date) => {
    if(!date) return ''
    return new Date(date).toLocaleDateString()
}

onMounted(() => {
  loadClasses()
})
</script>

<style scoped>
.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
}
.class-card {
  cursor: pointer;
  transition: all 0.3s;
  margin-bottom: 20px;
}
.class-card:hover {
  transform: translateY(-5px);
  box-shadow: 0 2px 12px 0 rgba(0,0,0,.1);
}
.card-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.code {
  font-weight: bold;
  color: #409EFF;
  font-size: 16px;
}
</style>
