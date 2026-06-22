<template>
  <div class="practice-container">
    <el-card>
      <template #header>
        <div class="practice-header">
          <span>练习模式 ({{ currentIndex + 1 }}/{{ questions.length }})</span>
          <el-button type="danger" size="small" @click="quit">退出练习</el-button>
        </div>
      </template>
      
      <div v-if="currentQuestion" class="question-content">
        <div class="question-title">
          <el-tag size="small" style="margin-right: 10px">
            {{ getTypeName(currentQuestion.type) }}
          </el-tag>
          {{ currentQuestion.content }}
        </div>
        
        <!-- Options area -->
        <div class="options-area" v-if="['single', 'multi'].includes(currentQuestion.type)">
           <el-radio-group v-model="userAnswer" v-if="currentQuestion.type === 'single'" :disabled="isSubmitted">
              <el-radio v-for="(opt, idx) in parseOptions(currentQuestion.optionsJson)" :key="idx" :label="idx + ''" class="option-item">
                {{ String.fromCharCode(65 + idx) }}. {{ opt }}
              </el-radio>
           </el-radio-group>
           
           <el-checkbox-group v-model="userAnswerArr" v-if="currentQuestion.type === 'multi'" :disabled="isSubmitted">
              <el-checkbox v-for="(opt, idx) in parseOptions(currentQuestion.optionsJson)" :key="idx" :label="idx + ''" class="option-item">
                {{ String.fromCharCode(65 + idx) }}. {{ opt }}
              </el-checkbox>
           </el-checkbox-group>
        </div>

        <div class="options-area" v-else-if="currentQuestion.type === 'judge'">
            <el-radio-group v-model="userAnswer" :disabled="isSubmitted">
                <el-radio label="正确">正确</el-radio>
                <el-radio label="错误">错误</el-radio>
            </el-radio-group>
        </div>

        <div class="input-area" v-else>
            <el-input type="textarea" v-model="userAnswer" :disabled="isSubmitted" rows="4"></el-input>
        </div>

        <!-- Result area -->
        <div v-if="result" class="result-area" :class="{ 'correct': result.isCorrect, 'wrong': !result.isCorrect }">
            <div class="result-title">
                <el-icon v-if="result.isCorrect"><Select /></el-icon>
                <el-icon v-else><CloseBold /></el-icon>
                {{ result.isCorrect ? '回答正确' : '回答错误' }}
                
                <el-button v-if="result.isCorrect && isWrongMode" 
                           type="primary" link 
                           size="small" 
                           style="margin-left: auto;"
                           @click="markMastered">
                    标记为已掌握
                </el-button>
            </div>
            <div class="result-detail">
                <p><strong>正确答案：</strong>{{ formatAnswer(result.correctAnswer, currentQuestion.type) }}</p>
                <p><strong>解析：</strong>{{ result.analysis || '暂无解析' }}</p>
            </div>
        </div>

        <!-- Actions -->
        <div class="action-footer">
            <el-button type="primary" @click="submit" v-if="!isSubmitted">提交答案</el-button>
            <el-button type="success" @click="next" v-else>{{ isLast ? '完成练习' : '下一题' }}</el-button>
        </div>
      </div>
      <div v-else class="loading">
        题目加载中...
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import request from '@/utils/request'
import { ElMessage, ElMessageBox } from 'element-plus'

const route = useRoute()
const router = useRouter()
const practiceId = route.params.id
const questions = ref([])
const currentIndex = ref(0)
const userAnswer = ref('')
const userAnswerArr = ref([]) // For multi choice
const isSubmitted = ref(false)
const result = ref(null)
const isWrongMode = ref(false)

const currentQuestion = computed(() => questions.value[currentIndex.value])
const isLast = computed(() => currentIndex.value === questions.value.length - 1)

onMounted(() => {
    if (history.state.questions) {
        questions.value = history.state.questions
        // Check if we are in wrong mode (passed from Practice.vue via state or maybe we should check practice info)
        // For simplicity, let's assume if questions came from wrong book practice, we set isWrongMode.
        // Actually, backend practice info has mode. We can fetch practice info.
        fetchPracticeInfo()
    } else {
        // Fallback: fetch questions if refreshed (not implemented in backend yet, strictly speaking, but let's handle graceful fail)
        // Ideally we should have an API to get practice details.
        // For now, if no state, redirect back.
        ElMessage.warning('练习会话失效，请重新开始')
        router.push('/practices')
    }
})

const fetchPracticeInfo = () => {
    request.get(`/practices/${practiceId}`).then(res => {
        if (res.code === '200') {
            isWrongMode.value = res.data.mode === 'wrong'
        }
    })
}

const getTypeName = (type) => {
    const map = { single: '单选题', multi: '多选题', judge: '判断题', short: '简答题' }
    return map[type] || type
}

const parseOptions = (json) => {
    try {
        return JSON.parse(json)
    } catch (e) {
        return []
    }
}

const formatAnswer = (ans, type) => {
    if (type === 'single' || type === 'multi') {
        // Assume ans is index string "0" or JSON array "[\"0\",\"1\"]"
        try {
            // If it's a JSON array string
            if (ans.startsWith('[')) {
                const arr = JSON.parse(ans)
                return arr.map(i => String.fromCharCode(65 + parseInt(i))).join(', ')
            }
            // Single index
            return String.fromCharCode(65 + parseInt(ans))
        } catch (e) {
            return ans
        }
    }
    return ans
}

const submit = () => {
    if (!userAnswer.value && userAnswerArr.value.length === 0) {
        ElMessage.warning('请先作答')
        return
    }

    let finalAnswer = userAnswer.value
    if (currentQuestion.value.type === 'multi') {
        // Sort to ensure consistency "0", "2" vs "2", "0"
        finalAnswer = JSON.stringify(userAnswerArr.value.sort())
    }

    request.post(`/practices/${practiceId}/submit`, {
        questionId: currentQuestion.value.id,
        answer: finalAnswer
    }).then(res => {
        if (res.code === '200') {
            result.value = res.data
            isSubmitted.value = true
        }
    })
}

const markMastered = () => {
    ElMessageBox.confirm('确定将此题标记为已掌握吗？后续练习将不再出现（除非取消勾选仅未掌握）。', '提示', {
        type: 'info'
    }).then(() => {
        request.put(`/practices/${practiceId}/master/${currentQuestion.value.id}?mastered=true`).then(res => {
            if (res.code === '200') {
                ElMessage.success('标记成功')
            }
        })
    })
}

const next = () => {
    if (isLast.value) {
        ElMessageBox.alert('练习已结束，查看报告？', '提示', {
            confirmButtonText: '查看报告',
            callback: () => {
                router.push(`/practice/${practiceId}/result`)
            }
        })
    } else {
        currentIndex.value++
        userAnswer.value = ''
        userAnswerArr.value = []
        isSubmitted.value = false
        result.value = null
    }
}

const quit = () => {
    ElMessageBox.confirm('确定退出练习吗？进度将不会保存。', '提示', {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
    }).then(() => {
        router.push('/practices')
    })
}

</script>

<style scoped>
.practice-container {
    max-width: 800px;
    margin: 20px auto;
}
.practice-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.question-title {
    font-size: 18px;
    margin-bottom: 20px;
    line-height: 1.5;
}
.options-area {
    display: flex;
    flex-direction: column;
}
.option-item {
    display: flex;
    margin: 10px 0;
    font-size: 16px;
    width: 100%;
    white-space: normal;
    height: auto;
}
:deep(.el-radio__label), :deep(.el-checkbox__label) {
    white-space: normal;
    line-height: 1.5;
}
.action-footer {
    margin-top: 30px;
    text-align: center;
}
.result-area {
    margin-top: 20px;
    padding: 15px;
    border-radius: 4px;
    background-color: #f4f4f5;
}
.result-area.correct {
    background-color: #f0f9eb;
    color: #67c23a;
}
.result-area.wrong {
    background-color: #fef0f0;
    color: #f56c6c;
}
.result-title {
    font-weight: bold;
    font-size: 16px;
    display: flex;
    align-items: center;
    gap: 5px;
}
.result-detail {
    margin-top: 10px;
    color: #606266;
}
</style>