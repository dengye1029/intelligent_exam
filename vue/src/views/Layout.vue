<template>
  <div class="common-layout">
    <el-container>
      <el-aside width="200px" class="aside">
        <div class="logo">在线练习与测试系统</div>
        <el-menu
          :default-active="$route.path"
          router
          class="el-menu-vertical-demo"
        >
          <el-menu-item index="/">
            <el-icon><House /></el-icon>
            <span>系统首页</span>
          </el-menu-item>
          <el-menu-item index="/questions" v-if="user.role === 'teacher' || user.role === 'admin'">
            <el-icon><Document /></el-icon>
            <span>题库管理</span>
          </el-menu-item>
          <el-menu-item index="/papers" v-if="user.role === 'teacher' || user.role === 'admin'">
             <el-icon><Files /></el-icon>
             <span>试卷管理</span>
          </el-menu-item>
          <el-menu-item index="/exams">
            <el-icon><Monitor /></el-icon>
            <span>考试管理</span>
          </el-menu-item>
          <el-menu-item index="/practices">
             <el-icon><Edit /></el-icon>
             <span>练习中心</span>
          </el-menu-item>
          <!-- Class Management for Teacher -->
          <el-menu-item index="/classes" v-if="user.role === 'teacher' || user.role === 'admin'">
            <el-icon><School /></el-icon>
            <span>班级管理</span>
          </el-menu-item>
          <el-menu-item index="/users" v-if="user.role === 'admin'">
             <el-icon><User /></el-icon>
             <span>角色管理</span>
          </el-menu-item>
          <!-- My Class for Student -->
          <el-menu-item index="/my-class" v-if="user.role === 'student'">
             <el-icon><UserFilled /></el-icon>
             <span>我的班级</span>
          </el-menu-item>
        </el-menu>
      </el-aside>
      <el-container>
        <el-header class="header">
          <div class="header-left">
             <!-- Breadcrumb could go here -->
          </div>
          <div class="header-right">
            <el-button type="primary" link @click="goProfile">个人中心</el-button>
            <el-divider direction="vertical" />
            <el-button type="danger" link @click="logout">退出登录</el-button>
            <el-divider direction="vertical" />
            <span class="user-name">{{ user?.name || user?.username }}</span>
          </div>
        </el-header>
        <el-main>
          <router-view />
        </el-main>
      </el-container>
    </el-container>
  </div>
</template>

<script setup>
import { useRouter } from 'vue-router'
import { onMounted, onUnmounted, ref } from 'vue'
import request from '@/utils/request'

const router = useRouter()
const user = ref(JSON.parse(sessionStorage.getItem('user') || '{}'))

const logout = () => {
  request.post('/auth/logout').finally(() => {
    sessionStorage.removeItem('user')
    user.value = {}
    router.push('/login')
  })
}

const goProfile = () => {
  router.push('/profile')
}

const syncUser = () => {
  user.value = JSON.parse(sessionStorage.getItem('user') || '{}')
}

const refreshUser = () => {
  request.get('/auth/me').then(res => {
    sessionStorage.setItem('user', JSON.stringify(res.data))
    syncUser()
  })
}

onMounted(() => {
  window.addEventListener('user-updated', syncUser)
  if (!user.value?.id) {
    refreshUser()
  }
})

onUnmounted(() => {
  window.removeEventListener('user-updated', syncUser)
})
</script>

<style scoped>
.common-layout {
  height: 100vh;
}
.el-container {
  height: 100%;
}
.aside {
  background-color: #304156;
  color: white;
}
.logo {
  height: 60px;
  line-height: 60px;
  text-align: center;
  font-size: 18px;
  font-weight: bold;
  color: white;
}
.header {
  background-color: white;
  border-bottom: 1px solid #e6e6e6;
  display: flex;
  justify-content: space-between;
  align-items: center;
}
.el-menu {
  border-right: none;
  background-color: #304156;
}
.el-menu-item {
  color: #bfcbd9;
}
.el-menu-item.is-active {
  color: #409EFF;
  background-color: #263445;
}
.el-menu-item:hover {
    background-color: #263445;
}
.header-right {
  display: flex;
  align-items: center;
}
.user-name {
  color: #303133;
}
</style>
