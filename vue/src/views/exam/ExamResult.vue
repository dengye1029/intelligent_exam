<template>
  <div class="exam-result">
    <el-page-header content="考试成绩单" @back="$router.back()" />
    
    <el-card v-loading="loading" style="margin-top: 20px; max-width: 900px; margin-left: auto; margin-right: auto;">
        <div v-if="result">
            <div class="score-board">
                <div class="total-score">
                    <span class="label">总分</span>
                    <span class="value">{{ result.record.totalScore }}</span>
                </div>
                <div class="rank">
                    <span class="label">班级排名</span>
                    <span class="value">{{ result.rank }}</span>
                </div>
            </div>

            <div class="type-scores">
                <h3>各题型得分</h3>
                <el-descriptions border :column="4">
                    <el-descriptions-item v-for="(score, type) in result.typeScores" :key="type" :label="getTypeName(type)">
                        {{ score }}
                    </el-descriptions-item>
                </el-descriptions>
            </div>

            <div class="detail-section">
                <h3>答题详情</h3>
                <div v-for="(q, index) in result.questions" :key="q.questionId" class="q-item">
                    <div class="q-title">
                        {{ index + 1 }}. {{ q.content }} ({{ q.score }}分)
                        <el-tag size="small" :type="isCorrect(q.questionId) ? 'success' : 'danger'">
                            {{ isCorrect(q.questionId) ? '正确' : '错误' }} (+{{ getScore(q.questionId) }})
                        </el-tag>
                    </div>
                    <div class="q-content">
                        <div><strong>您的答案：</strong>{{ getMyAnswer(q.questionId) }}</div>
                        <div><strong>正确答案：</strong>{{ q.answer }}</div>
                        <div><strong>解析：</strong>{{ q.analysis || '暂无' }}</div>
                    </div>
                </div>
            </div>
        </div>
        <el-empty v-else description="暂无成绩数据" />
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import request from '@/utils/request'

const route = useRoute()
const loading = ref(false)
const result = ref(null)

const loadResult = () => {
    loading.value = true
    request.get(`/exams/${route.params.id}/result`).then(res => {
        if (res.code === '200') {
            result.value = res.data
        }
    }).finally(() => loading.value = false)
}

const getTypeName = (type) => {
    const map = { single: '单选题', multi: '多选题', judge: '判断题', short: '简答题' }
    return map[type] || type
}

const getMyAnswer = (qId) => {
    const ans = result.value.answers.find(a => a.questionId === qId)
    return ans ? ans.userAnswer : '未作答'
}

const isCorrect = (qId) => {
    const ans = result.value.answers.find(a => a.questionId === qId)
    return ans && ans.isCorrect === 1
}

const getScore = (qId) => {
    const ans = result.value.answers.find(a => a.questionId === qId)
    return ans ? ans.score : 0
}

onMounted(() => {
    loadResult()
})
</script>

<style scoped>
.score-board {
    display: flex;
    justify-content: center;
    gap: 50px;
    margin-bottom: 30px;
    background: #f5f7fa;
    padding: 30px;
    border-radius: 8px;
}
.total-score, .rank {
    text-align: center;
}
.label {
    display: block;
    font-size: 14px;
    color: #909399;
    margin-bottom: 10px;
}
.value {
    font-size: 36px;
    font-weight: bold;
    color: #409EFF;
}
.type-scores {
    margin-bottom: 30px;
}
.detail-section h3, .type-scores h3 {
    border-left: 4px solid #409EFF;
    padding-left: 10px;
    margin-bottom: 15px;
}
.q-item {
    margin-bottom: 20px;
    border-bottom: 1px solid #ebeef5;
    padding-bottom: 15px;
}
.q-title {
    font-size: 16px;
    margin-bottom: 10px;
    display: flex;
    align-items: center;
    gap: 10px;
}
.q-content {
    background: #fafafa;
    padding: 10px;
    border-radius: 4px;
    color: #606266;
    line-height: 1.8;
}
</style>
