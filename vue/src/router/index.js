import { createRouter, createWebHistory } from 'vue-router'
import Layout from '../views/Layout.vue'
import Login from '../views/Login.vue'
import request from '@/utils/request'

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    {
      path: '/login',
      name: 'Login',
      component: Login
    },
    {
      path: '/',
      component: Layout,
      redirect: '/home',
      children: [
        {
          path: 'home',
          name: 'Home',
          component: () => import('../views/Home.vue')
        },
        {
          path: 'profile',
          name: 'Profile',
          component: () => import('../views/Profile.vue')
        },
        {
          path: 'questions',
          name: 'Question',
          component: () => import('../views/Question.vue')
        },
        // Add other routes here
        {
          path: 'users',
          name: 'UserManagement',
          component: () => import('../views/user/UserManagement.vue')
        },
        {
          path: 'papers',
          name: 'PaperList',
          component: () => import('../views/paper/PaperList.vue')
        },
        {
          path: 'papers/create',
          name: 'PaperCreate',
          component: () => import('../views/paper/PaperEdit.vue')
        },
        {
          path: 'papers/edit/:id',
          name: 'PaperEdit',
          component: () => import('../views/paper/PaperEdit.vue')
        },
        {
          path: 'papers/preview/:id',
          name: 'PaperPreview',
          component: () => import('../views/paper/PaperPreview.vue')
        },
        {
          path: 'exams',
          name: 'ExamList',
          component: () => import('../views/exam/ExamList.vue')
        },
        {
          path: 'exams/create',
          name: 'ExamCreate',
          component: () => import('../views/exam/ExamEdit.vue')
        },
        {
          path: 'exams/edit/:id',
          name: 'ExamEdit',
          component: () => import('../views/exam/ExamEdit.vue')
        },
        {
          path: 'exams/:id/grading',
          name: 'ExamGradingList',
          component: () => import('../views/exam/ExamGradingList.vue')
        },
        {
          path: 'exams/:id/grading/:recordId',
          name: 'ExamGradingDetail',
          component: () => import('../views/exam/ExamGradingDetail.vue')
        },
        {
          path: 'exam/:id',
          name: 'ExamDetail',
          component: () => import('../views/ExamDetail.vue')
        },
        {
          path: 'exam/:id/result',
          name: 'ExamResult',
          component: () => import('../views/exam/ExamResult.vue')
        },
        {
          path: 'practices',
          name: 'Practice',
          component: () => import('../views/Practice.vue')
        },
        {
          path: 'practice/:id',
          name: 'PracticeDetail',
          component: () => import('../views/PracticeDetail.vue')
        },
        {
          path: 'practice/:id/result',
          name: 'PracticeResult',
          component: () => import('../views/PracticeResult.vue')
        },
        {
          path: 'stats',
          name: 'Stats',
          component: () => import('../views/Stats.vue')
        },
        {
          path: 'classes',
          name: 'ClassList',
          component: () => import('../views/class/ClassList.vue')
        },
        {
          path: 'classes/:id',
          name: 'ClassDetail',
          component: () => import('../views/class/ClassDetail.vue')
        },
        {
          path: 'my-class',
          name: 'MyClass',
          component: () => import('../views/class/MyClass.vue')
        },
        {
          path: 'exams/stats/:id',
          name: 'ExamStats',
          component: () => import('../views/Stats.vue') // Reusing stats or create new? The prompt didn't ask for specific Exam Stats page but "Class Management" stats. 
          // Wait, the prompt mentioned "Exam Management" stats in previous turn. 
          // Current task is "Class Management".
          // "Class Detail" page has stats.
          // I'll stick to Class routes.
        }
      ]
    }
  ]
})

router.beforeEach(async (to) => {
  if (to.path === '/login') return true

  const cached = sessionStorage.getItem('user')
  if (cached) return true

  try {
    const res = await request.get('/auth/me')
    sessionStorage.setItem('user', JSON.stringify(res.data))
    window.dispatchEvent(new Event('user-updated'))
    return true
  } catch (e) {
    return { path: '/login' }
  }
})

export default router
