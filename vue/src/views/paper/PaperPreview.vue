<template>
  <div class="paper-preview">
    <el-page-header content="试卷预览" @back="$router.back()" />
    
    <div class="paper-container" v-loading="loading">
        <div class="paper-title">{{ paper.name }}</div>
        <div class="paper-meta">
            <span>科目：{{ paper.course }}</span>
            <span>总分：{{ paper.totalScore }}</span>
            <span>时长：{{ paper.durationMinutes }}分钟</span>
        </div>
        <div class="paper-desc" v-if="paper.description">{{ paper.description }}</div>

        <div class="questions-area">
            <div v-for="(q, index) in questions" :key="index" class="p-question">
                <div class="pq-title">
                    <span class="pq-index">{{ index + 1 }}.</span>
                    <span class="pq-score">({{ q.score }}分)</span>
                    <span class="pq-content">{{ q.content }}</span>
                </div>
                
                <div class="pq-options" v-if="['single', 'multi'].includes(q.type)">
                    <div v-for="(opt, idx) in parseOptions(q.optionsJson)" :key="idx" class="pq-option">
                        {{ String.fromCharCode(65 + idx) }}. {{ opt }}
                    </div>
                </div>
                
                <div class="pq-answer" v-if="showAnswer">
                    <div><strong>参考答案：</strong>{{ q.answer }}</div>
                    <div><strong>解析：</strong>{{ q.analysis || '暂无' }}</div>
                </div>
            </div>
        </div>
        
        <div class="actions">
            <el-checkbox v-model="showAnswer" label="显示答案与解析" border />
            <el-button type="primary" @click="printPaper">打印试卷</el-button>
        </div>
    </div>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { useRoute } from 'vue-router'
import request from '@/utils/request'

const route = useRoute()
const loading = ref(false)
const paper = reactive({})
const questions = ref([])
const showAnswer = ref(false)

const loadPaper = () => {
    loading.value = true
    request.get(`/papers/${route.params.id}`).then(res => {
        if (res.code === '200') {
            Object.assign(paper, res.data.paper)
            questions.value = res.data.questions
        }
    }).finally(() => loading.value = false)
}

const parseOptions = (json) => {
    try {
        return JSON.parse(json)
    } catch (e) {
        return []
    }
}

const printPaper = () => {
    window.print()
}

onMounted(() => {
    loadPaper()
})
</script>

<style scoped>
.paper-preview {
    max-width: 900px;
    margin: 0 auto;
}
.paper-container {
    background: #fff;
    padding: 40px;
    margin-top: 20px;
    box-shadow: 0 2px 12px 0 rgba(0,0,0,0.1);
    min-height: 500px;
}
.paper-title {
    text-align: center;
    font-size: 24px;
    font-weight: bold;
    margin-bottom: 20px;
}
.paper-meta {
    text-align: center;
    color: #666;
    margin-bottom: 20px;
    display: flex;
    justify-content: center;
    gap: 30px;
}
.paper-desc {
    background: #f4f4f5;
    padding: 10px;
    border-radius: 4px;
    margin-bottom: 30px;
    color: #606266;
}
.questions-area {
    display: flex;
    flex-direction: column;
    gap: 20px;
}
.p-question {
    margin-bottom: 15px;
}
.pq-title {
    font-size: 16px;
    margin-bottom: 10px;
    line-height: 1.6;
}
.pq-index {
    font-weight: bold;
    margin-right: 5px;
}
.pq-score {
    color: #909399;
    margin-right: 10px;
}
.pq-options {
    margin-left: 20px;
}
.pq-option {
    margin-bottom: 5px;
}
.pq-answer {
    margin-top: 10px;
    padding: 10px;
    background: #f0f9eb;
    border-radius: 4px;
    color: #67c23a;
    font-size: 14px;
}
.actions {
    margin-top: 40px;
    text-align: center;
    display: flex;
    justify-content: center;
    gap: 20px;
}

@media print {
    .el-page-header, .actions {
        display: none;
    }
    .paper-container {
        box-shadow: none;
        padding: 0;
        margin: 0;
    }
}
</style>
