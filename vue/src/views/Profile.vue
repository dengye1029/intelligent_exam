<template>
  <div>
    <el-page-header content="个人中心" @back="goBack" />

    <el-row :gutter="20" style="margin-top: 16px">
      <el-col :span="10">
        <el-card>
          <template #header>基本信息</template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="用户名">{{ user?.username || '-' }}</el-descriptions-item>
            <el-descriptions-item label="姓名">{{ user?.name || '-' }}</el-descriptions-item>
            <el-descriptions-item label="角色">{{ roleText }}</el-descriptions-item>
            <el-descriptions-item label="注册时间">{{ formatTime(user?.createdAt) }}</el-descriptions-item>
            <el-descriptions-item label="最后登录时间">{{ formatTime(user?.lastLoginAt) }}</el-descriptions-item>
          </el-descriptions>
        </el-card>

        <el-card style="margin-top: 16px">
          <template #header>题库学习概览</template>
          <el-descriptions :column="1" border>
            <el-descriptions-item label="累计练习次数">{{ summary.practiceCount ?? 0 }}</el-descriptions-item>
            <el-descriptions-item label="错题数量">{{ summary.wrongCount ?? 0 }}</el-descriptions-item>
            <el-descriptions-item label="最近练习时间">{{ formatTime(summary.lastPracticeAt) }}</el-descriptions-item>
          </el-descriptions>
        </el-card>
      </el-col>

      <el-col :span="14">
        <el-card>
          <template #header>个人信息编辑</template>
          <el-form :model="profileForm" label-width="90px">
            <el-form-item label="昵称">
              <el-input v-model="profileForm.nickname" placeholder="请输入昵称" />
            </el-form-item>
            <el-form-item label="头像">
              <el-input v-model="profileForm.avatar" placeholder="请输入头像URL" />
            </el-form-item>
            <el-form-item label="电话">
              <el-input v-model="profileForm.phone" placeholder="请输入电话" />
            </el-form-item>
            <el-form-item label="邮箱">
              <el-input v-model="profileForm.email" placeholder="请输入邮箱" />
            </el-form-item>
            <el-form-item label="班级">
              <el-input v-model="profileForm.className" placeholder="请输入班级" />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="saveProfile" :loading="savingProfile">保存修改</el-button>
              <el-button @click="resetProfile">重置</el-button>
            </el-form-item>
          </el-form>
        </el-card>

        <el-card style="margin-top: 16px">
          <template #header>修改密码</template>
          <el-form :model="passwordForm" label-width="90px">
            <el-form-item label="原密码">
              <el-input v-model="passwordForm.oldPassword" type="password" placeholder="请输入原密码" show-password />
            </el-form-item>
            <el-form-item label="新密码">
              <el-input v-model="passwordForm.newPassword" type="password" placeholder="请输入新密码" show-password />
            </el-form-item>
            <el-form-item label="确认新密码">
              <el-input v-model="passwordForm.confirmPassword" type="password" placeholder="请再次输入新密码" show-password />
            </el-form-item>
            <el-form-item>
              <el-button type="primary" @click="changePassword" :loading="savingPassword">确认修改</el-button>
            </el-form-item>
          </el-form>
        </el-card>

        <el-card style="margin-top: 16px">
          <template #header>练习历史</template>
          <el-table :data="practiceRecords" border stripe>
            <el-table-column prop="id" label="ID" width="70" />
            <el-table-column prop="mode" label="模式" width="120" />
            <el-table-column prop="totalScore" label="得分" width="120" />
            <el-table-column prop="createdAt" label="开始时间">
              <template #default="scope">{{ formatTime(scope.row.createdAt) }}</template>
            </el-table-column>
            <el-table-column prop="finishedAt" label="结束时间">
              <template #default="scope">{{ formatTime(scope.row.finishedAt) }}</template>
            </el-table-column>
          </el-table>
        </el-card>
      </el-col>
    </el-row>
  </div>
</template>

<script setup>
import { computed, onMounted, reactive, ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import request from '@/utils/request'

const router = useRouter()
const user = ref({})
const summary = reactive({
  practiceCount: 0,
  wrongCount: 0,
  lastPracticeAt: null
})
const practiceRecords = ref([])

const profileForm = reactive({
  nickname: '',
  avatar: '',
  phone: '',
  email: '',
  className: ''
})
const passwordForm = reactive({
  oldPassword: '',
  newPassword: '',
  confirmPassword: ''
})

const savingProfile = ref(false)
const savingPassword = ref(false)

const roleText = computed(() => {
  if (user.value?.role === 'teacher') return '教师'
  if (user.value?.role === 'student') return '学生'
  if (user.value?.role) return user.value.role
  return '-'
})

const formatTime = (val) => {
  if (!val) return '-'
  const d = new Date(val)
  if (isNaN(d.getTime())) return String(val)
  const pad = (n) => String(n).padStart(2, '0')
  return `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())} ${pad(d.getHours())}:${pad(d.getMinutes())}:${pad(d.getSeconds())}`
}

const loadMe = async () => {
  const res = await request.get('/auth/me')
  user.value = res.data || {}
  sessionStorage.setItem('user', JSON.stringify(user.value))
  window.dispatchEvent(new Event('user-updated'))
  resetProfile()
}

const loadSummary = async () => {
  const res = await request.get('/practices/my/summary')
  Object.assign(summary, res.data || {})
}

const loadHistory = async () => {
  const res = await request.get('/practices/my', { params: { page: 1, pageSize: 10 } })
  practiceRecords.value = res.data?.records || []
}

const resetProfile = () => {
  profileForm.nickname = user.value?.nickname || ''
  profileForm.avatar = user.value?.avatar || ''
  profileForm.phone = user.value?.phone || ''
  profileForm.email = user.value?.email || ''
  profileForm.className = user.value?.className || ''
}

const saveProfile = async () => {
  savingProfile.value = true
  try {
    const res = await request.put('/auth/me', { ...profileForm })
    user.value = res.data || {}
    sessionStorage.setItem('user', JSON.stringify(user.value))
    window.dispatchEvent(new Event('user-updated'))
    ElMessage.success('保存成功')
  } finally {
    savingProfile.value = false
  }
}

const changePassword = async () => {
  if (!passwordForm.oldPassword || !passwordForm.newPassword) {
    ElMessage.error('请填写原密码和新密码')
    return
  }
  if (passwordForm.newPassword !== passwordForm.confirmPassword) {
    ElMessage.error('两次输入的新密码不一致')
    return
  }
  savingPassword.value = true
  try {
    await request.post('/auth/password', {
      oldPassword: passwordForm.oldPassword,
      newPassword: passwordForm.newPassword
    })
    passwordForm.oldPassword = ''
    passwordForm.newPassword = ''
    passwordForm.confirmPassword = ''
    ElMessage.success('密码修改成功')
  } finally {
    savingPassword.value = false
  }
}

const goBack = () => {
  router.back()
}

onMounted(async () => {
  await loadMe()
  await Promise.all([loadSummary(), loadHistory()])
})
</script>

