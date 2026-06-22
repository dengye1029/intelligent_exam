<template>
  <div class="exam-container">
    <el-card v-loading="loading">
      <template #header>
        <div class="exam-header">
          <span>{{ exam.name }}</span>
          <div class="timer" :class="{ 'urgent': remainingTime < 300 }">
             剩余时间: {{ formatDuration(remainingTime) }}
          </div>
        </div>
      </template>
      
      <div v-for="(q, index) in questions" :key="q.questionId" class="question-item">
        <div class="question-title">
          {{ index + 1 }}. {{ q.content }} ({{ q.score }} 分)
          <el-tag size="small">{{ getTypeName(q.type) }}</el-tag>
        </div>
        <div class="question-options" v-if="['single', 'multi'].includes(q.type)">
             <el-radio-group v-model="answers[q.questionId]" v-if="q.type === 'single'">
                <el-radio v-for="(opt, idx) in parseOptions(q.optionsJson)" :key="idx" :label="idx + ''">
                    {{ String.fromCharCode(65 + idx) }}. {{ opt }}
                </el-radio>
             </el-radio-group>
             <el-checkbox-group v-model="answersArr[q.questionId]" v-if="q.type === 'multi'">
                <el-checkbox v-for="(opt, idx) in parseOptions(q.optionsJson)" :key="idx" :label="idx + ''">
                    {{ String.fromCharCode(65 + idx) }}. {{ opt }}
                </el-checkbox>
             </el-checkbox-group>
        </div>
        <div class="question-options" v-else-if="q.type === 'judge'">
            <el-radio-group v-model="answers[q.questionId]">
                <el-radio label="正确">正确</el-radio>
                <el-radio label="错误">错误</el-radio>
            </el-radio-group>
        </div>
        <div class="question-input" v-else>
             <el-input type="textarea" v-model="answers[q.questionId]" placeholder="请输入您的答案" rows="4"></el-input>
        </div>
      </div>

      <div class="exam-footer">
        <el-button type="primary" @click="submitExam" :loading="submitting">提交试卷</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, onUnmounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import request from '@/utils/request'
import { ElMessage, ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const examId = route.params.id
const loading = ref(false)
const submitting = ref(false)
const exam = ref({})
const questions = ref([])
const answers = reactive({})
const answersArr = reactive({}) // For multi-choice
const remainingTime = ref(0)
const statusTimer = ref(null)
let timer = null

const loadExam = () => {
    loading.value = true
    request.get(`/exams/${examId}/detail`).then(res => {
        if (res.code === '200') {
            exam.value = res.data.exam
            questions.value = res.data.questions
            
            // Check if already cancelled
            if (exam.value.status === 3) {
                 ElMessage.error('考试已取消')
                 router.push('/exams')
                 return
            }

            // Calculate remaining time
            const now = new Date()
            const end = new Date(exam.value.endTime)
            const diff = Math.floor((end - now) / 1000)
            if (diff <= 0) {
                ElMessage.error('考试已结束')
                router.push('/exams')
                return
            }
            remainingTime.value = diff
            startTimer()
            startStatusCheck()
        }
    }).finally(() => loading.value = false)
}

const startStatusCheck = () => {
    statusTimer.value = setInterval(() => {
        request.get(`/exams/${examId}`).then(res => {
            if (res.code === '200' && res.data.status === 3) {
                clearInterval(statusTimer.value)
                clearInterval(timer)
                ElMessageBox.alert('考试已被取消，即将退出', '提示', {
                    confirmButtonText: '确定',
                    callback: () => {
                        router.push('/exams')
                    }
                })
            }
        })
    }, 10000) // Check every 10 seconds
}

const startTimer = () => {
    timer = setInterval(() => {
        if (remainingTime.value > 0) {
            remainingTime.value--
        } else {
            clearInterval(timer)
            ElMessage.warning('考试时间到，自动提交中...')
            submitExam()
        }
    }, 1000)
}

const formatDuration = (seconds) => {
    const h = Math.floor(seconds / 3600)
    const m = Math.floor((seconds % 3600) / 60)
    const s = seconds % 60
    return `${h}:${String(m).padStart(2, '0')}:${String(s).padStart(2, '0')}`
}

const parseOptions = (json) => {
    try {
        return JSON.parse(json)
    } catch (e) {
        return []
    }
}

const getTypeName = (type) => {
    const map = { single: '单选题', multi: '多选题', judge: '判断题', short: '简答题' }
    return map[type] || type
}

const submitExam = () => {
    if (remainingTime.value > 0) {
        ElMessageBox.confirm('确定提交试卷吗？提交后不可修改。', '提示', { type: 'warning' }).then(() => {
            doSubmit()
        })
    } else {
        doSubmit()
    }
}

const doSubmit = () => {
    submitting.value = true
    
    // Process multi answers
    const finalAnswers = { ...answers }
    for (const qId in answersArr) {
        if (answersArr[qId] && answersArr[qId].length > 0) {
            finalAnswers[qId] = JSON.stringify(answersArr[qId].sort())
        }
    }

    request.post(`/exams/${examId}/submit`, { answers: finalAnswers }).then(res => {
        if (res.code === '200') {
            ElMessage.success('提交成功')
            router.push('/exams') // Ideally go to result page if allowed
        }
    }).finally(() => submitting.value = false)
}

onMounted(() => {
    loadExam()
})

onUnmounted(() => {
    if (timer) clearInterval(timer)
    if (statusTimer.value) clearInterval(statusTimer.value)
})
</script>

<style scoped>
.exam-container {
    max-width: 800px;
    margin: 0 auto;
    padding: 20px;
}
.exam-header {
    display: flex;
    justify-content: space-between;
    font-weight: bold;
    font-size: 18px;
}
.timer {
    color: #409EFF;
}
.timer.urgent {
    color: #F56C6C;
}
.question-item {
    margin-bottom: 20px;
    border-bottom: 1px solid #eee;
    padding-bottom: 20px;
}
.question-title {
    font-size: 16px;
    margin-bottom: 10px;
}
.exam-footer {
    text-align: center;
    margin-top: 20px;
}
.question-options {
    display: flex;
    flex-direction: column;
    margin-left: 20px;
}
.el-radio, .el-checkbox {
    margin-bottom: 10px;
    white-space: normal;
    height: auto;
}
</style>
