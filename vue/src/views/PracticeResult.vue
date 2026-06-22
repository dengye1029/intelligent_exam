<template>
  <div class="result-container">
    <el-card>
      <template #header>
        <div class="result-header">
          <span>练习报告</span>
        </div>
      </template>
      
      <div v-if="report" class="report-content">
        <el-row :gutter="20">
          <el-col :span="8">
            <div class="stat-item">
              <div class="stat-value">{{ report.totalQuestions }}</div>
              <div class="stat-label">答题数量</div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="stat-item">
              <div class="stat-value">{{ report.correctCount }}</div>
              <div class="stat-label">正确数量</div>
            </div>
          </el-col>
          <el-col :span="8">
            <div class="stat-item">
              <div class="stat-value">{{ report.accuracy.toFixed(1) }}%</div>
              <div class="stat-label">正确率</div>
            </div>
          </el-col>
        </el-row>

        <div v-if="report.knowledgePointAnalysis && report.knowledgePointAnalysis.length > 0" class="analysis-section">
            <h3>知识点掌握情况</h3>
            <el-table :data="report.knowledgePointAnalysis" style="width: 100%" stripe border>
                <el-table-column prop="name" label="知识点" />
                <el-table-column prop="total" label="答题数" width="100" align="center" />
                <el-table-column prop="correct" label="正确数" width="100" align="center" />
                <el-table-column label="正确率" width="120" align="center">
                    <template #default="scope">
                        <el-tag :type="scope.row.accuracy >= 60 ? 'success' : 'danger'">
                            {{ scope.row.accuracy.toFixed(1) }}%
                        </el-tag>
                    </template>
                </el-table-column>
            </el-table>
        </div>

        <div v-if="report.recommendations && report.recommendations.length > 0" class="analysis-section">
            <h3>智能推荐练习</h3>
            <p style="color: #666; margin-bottom: 10px;">根据您的错题情况，为您推荐以下题目进行巩固：</p>
            <el-table :data="report.recommendations" style="width: 100%" stripe border>
                 <el-table-column prop="content" label="题目内容" show-overflow-tooltip />
                 <el-table-column prop="type" label="题型" width="100">
                     <template #default="scope">
                         {{ getTypeName(scope.row.type) }}
                     </template>
                 </el-table-column>
            </el-table>
             <div style="margin-top: 15px; text-align: center;">
                <el-button type="success" @click="startRecommendedPractice">练习推荐题目</el-button>
            </div>
        </div>

        <div class="actions">
            <el-button type="primary" @click="$router.push('/practices')">返回练习中心</el-button>
        </div>
      </div>
      <div v-else class="loading">
        正在生成报告...
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import request from '@/utils/request'

const route = useRoute()
const router = useRouter()
const practiceId = route.params.id
const report = ref(null)

onMounted(() => {
    request.get(`/practices/${practiceId}/report`).then(res => {
        if (res.code === '200') {
            report.value = res.data
        }
    })
})
const getTypeName = (type) => {
    const map = { single: '单选题', multi: '多选题', judge: '判断题', short: '简答题' }
    return map[type] || type
}

const startRecommendedPractice = () => {
    // Ideally we should have a 'create practice from questions' API, or just start a practice with these questions.
    // For simplicity, we can just navigate to PracticeDetail with these questions in state, 
    // simulating a practice. But better to create a practice record in backend.
    // However, backend createPractice currently doesn't support passing question IDs directly.
    // So let's just create a new random/special practice for now or just navigate with state (but backend won't have record).
    // Let's implement a quick client-side practice session without backend record for now, or just guide user.
    // Actually, to keep it consistent, let's just reuse the questions in state and pretend it's a practice, 
    // BUT we need a practice ID for submitting answers.
    // So we should probably call createPractice with a specific mode like "recommendation" and pass question IDs.
    // Since backend doesn't support that yet, let's just trigger a 'special' practice with the KPs of these questions.
    
    // Better approach: Since we have the questions, we can just start a practice session using them. 
    // But we need an ID. Let's just create a new 'random' practice and replace questions in state? No, that's hacky.
    
    // Let's go with: Start a special practice with KPs from recommendations.
    const kpIds = [...new Set(report.value.recommendations.map(q => q.knowledgePointId).filter(id => id))];
    if (kpIds.length > 0) {
        request.post('/practices/start', { 
            mode: 'special', 
            knowledgePointIds: kpIds 
        }).then(res => {
            if (res.code === '200') {
                router.push({
                    name: 'PracticeDetail',
                    params: { id: res.data.practiceId },
                    state: { questions: res.data.questions }
                })
            }
        })
    } else {
         // Fallback to random
         request.post('/practices/start', { mode: 'random' }).then(res => {
            if (res.code === '200') {
                router.push({
                    name: 'PracticeDetail',
                    params: { id: res.data.practiceId },
                    state: { questions: res.data.questions }
                })
            }
        })
    }
}
</script>

<style scoped>
.result-container {
    max-width: 800px;
    margin: 20px auto;
}
.stat-item {
    text-align: center;
    padding: 20px;
    background-color: #f5f7fa;
    border-radius: 4px;
}
.stat-value {
    font-size: 24px;
    font-weight: bold;
    color: #409EFF;
}
.stat-label {
    margin-top: 10px;
    color: #909399;
}
.analysis-section {
    margin-top: 30px;
}
.analysis-section h3 {
    margin-bottom: 15px;
    border-left: 4px solid #409EFF;
    padding-left: 10px;
}
.actions {
    margin-top: 40px;
    text-align: center;
}
</style>