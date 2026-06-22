<template>
  <div>
    <el-page-header title="返回" content="试卷批改" @back="goExamManage" />
    <el-card style="margin-top: 20px" v-loading="loading">
      <el-descriptions border :column="3" v-if="detail">
        <el-descriptions-item label="学生">{{ detail.studentName }}</el-descriptions-item>
        <el-descriptions-item label="客观题得分">{{ detail.objectiveScore }}</el-descriptions-item>
        <el-descriptions-item label="简答题总分">{{ detail.shortTotalScore }}</el-descriptions-item>
      </el-descriptions>

      <el-divider />

      <div v-for="(q, idx) in shortQuestions" :key="q.questionId" class="q-block">
        <div class="q-title">{{ idx + 1 }}. {{ q.content }}（满分 {{ q.score }}）</div>
        <div class="q-row"><span class="label">学生答案：</span><span>{{ q.userAnswer || '未作答' }}</span></div>
        <div class="q-row"><span class="label">参考答案：</span><span>{{ q.answer || '暂无' }}</span></div>
        <div class="q-row"><span class="label">参考解析：</span><span>{{ q.analysis || '暂无' }}</span></div>
        <div class="q-score">
          <span class="label">本题得分：</span>
          <el-input-number v-model="scores[q.questionId]" :min="0" :max="q.score" />
        </div>
      </div>

      <el-empty v-if="detail && shortQuestions.length === 0" description="该试卷无简答题，点击下方按钮完成批改" />

      <div class="footer">
        <el-button type="primary" :loading="saving" @click="submitGrading">提交批改</el-button>
      </div>
    </el-card>
  </div>
</template>

<script setup>
import { computed, reactive, ref, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import request from '@/utils/request'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const loading = ref(false)
const saving = ref(false)
const detail = ref(null)
const scores = reactive({})
const shortQuestions = computed(() => detail.value?.shortQuestions || [])

const loadDetail = () => {
  loading.value = true
  request.get(`/exams/${route.params.id}/grading/records/${route.params.recordId}`).then(res => {
    if (res.code === '200') {
      detail.value = res.data
      for (const q of shortQuestions.value) {
        scores[q.questionId] = q.currentScore ?? 0
      }
    } else {
      ElMessage.error(res.msg || '加载失败')
      router.push(`/exams/${route.params.id}/grading`)
    }
  }).finally(() => {
    loading.value = false
  })
}

const submitGrading = () => {
  if (!detail.value) return
  for (const q of detail.value.shortQuestions) {
    const v = scores[q.questionId]
    if (v === null || v === undefined || v < 0 || v > q.score) {
      ElMessage.warning('请检查简答题得分')
      return
    }
  }
  saving.value = true
  request.post(`/exams/${route.params.id}/grading/records/${route.params.recordId}`, {
    scores: { ...scores }
  }).then(res => {
    if (res.code === '200') {
      ElMessage.success('批改保存成功')
      router.push(`/exams/${route.params.id}/grading`)
    } else {
      ElMessage.error(res.msg || '保存失败')
    }
  }).finally(() => {
    saving.value = false
  })
}

onMounted(() => {
  loadDetail()
})

const goExamManage = () => {
  router.push('/exams')
}
</script>

<style scoped>
.q-block {
  border: 1px solid #ebeef5;
  border-radius: 6px;
  padding: 14px;
  margin-bottom: 14px;
}
.q-title {
  font-weight: 600;
  margin-bottom: 10px;
}
.q-row {
  margin-bottom: 8px;
  line-height: 1.6;
}
.label {
  color: #606266;
  margin-right: 6px;
}
.q-score {
  margin-top: 6px;
}
.footer {
  text-align: center;
  margin-top: 20px;
}
</style>
