<template>
  <div>
    <h2>练习模式</h2>
    <el-row :gutter="20">
      <el-col :span="8">
        <el-card shadow="hover" @click="startPractice('random')">
           <h3>随机练习</h3>
           <p>从所有知识点中随机抽取题目。</p>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" @click="startPractice('special')">
           <h3>专项练习</h3>
           <p>选择特定知识点进行练习。</p>
        </el-card>
      </el-col>
      <el-col :span="8">
        <el-card shadow="hover" @click="startPractice('wrong')">
           <h3>错题练习</h3>
           <p>回顾你的错题。</p>
        </el-card>
      </el-col>
    </el-row>

    <!-- 错题练习配置对话框 -->
    <el-dialog v-model="wrongDialogVisible" title="错题练习配置" width="40%">
      <el-form label-width="100px">
        <el-form-item label="练习范围">
          <el-radio-group v-model="wrongConfig.scope">
            <el-radio label="all">全部错题</el-radio>
            <el-radio label="unmastered">仅未掌握</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="特定知识点">
            <el-select v-model="wrongConfig.knowledgePointId" placeholder="不限" clearable>
                <el-option v-for="kp in knowledgePoints" :key="kp.id" :label="kp.name" :value="kp.id" />
            </el-select>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="wrongDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="startWrongPractice">开始练习</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- 专项练习选择对话框 -->
    <el-dialog v-model="specialDialogVisible" title="选择知识点" width="50%">
      <div v-loading="loading">
        <el-checkbox-group v-model="selectedKnowledgePoints">
          <el-checkbox v-for="kp in knowledgePoints" :key="kp.id" :label="kp.id">
            {{ kp.name }}
          </el-checkbox>
        </el-checkbox-group>
        <div v-if="knowledgePoints.length === 0" style="margin-top: 10px; color: #999;">暂无知识点数据</div>
      </div>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="specialDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="startSpecialPractice" :disabled="selectedKnowledgePoints.length === 0">
            开始练习
          </el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref } from 'vue'
import { useRouter } from 'vue-router'
import { ElMessage } from 'element-plus'
import request from '@/utils/request'

const router = useRouter()
const specialDialogVisible = ref(false)
const wrongDialogVisible = ref(false)
const knowledgePoints = ref([])
const selectedKnowledgePoints = ref([])
const wrongConfig = ref({
    scope: 'all',
    knowledgePointId: null
})
const loading = ref(false)

const startPractice = (mode) => {
    if (mode === 'special') {
        openSpecialDialog()
        return
    }
    if (mode === 'wrong') {
        openWrongDialog()
        return
    }
    
    request.post('/practices/start', { mode }).then(res => {
        if (res.code === '200') {
            router.push({
                name: 'PracticeDetail',
                params: { id: res.data.practiceId },
                state: { questions: res.data.questions }
            })
        }
    })
}

const openSpecialDialog = () => {
  specialDialogVisible.value = true
  // Reset selection
  selectedKnowledgePoints.value = []
  if (knowledgePoints.value.length === 0) {
    loadKnowledgePoints()
  }
}

const openWrongDialog = () => {
    wrongDialogVisible.value = true
    wrongConfig.value = { scope: 'all', knowledgePointId: null }
    if (knowledgePoints.value.length === 0) {
        loadKnowledgePoints()
    }
}

const loadKnowledgePoints = () => {
  loading.value = true
  request.get('/knowledge-points/all').then(res => {
    loading.value = false
    if (res.code === '200') {
      knowledgePoints.value = res.data
    } else {
      ElMessage.error(res.msg || '获取知识点失败')
    }
  }).catch(() => {
    loading.value = false
    ElMessage.error('网络错误')
  })
}

const startSpecialPractice = () => {
  if (selectedKnowledgePoints.value.length === 0) {
    ElMessage.warning('请至少选择一个知识点')
    return
  }

  request.post('/practices/start', { 
    mode: 'special', 
    knowledgePointIds: selectedKnowledgePoints.value 
  }).then(res => {
      if (res.code === '200') {
          specialDialogVisible.value = false
          router.push({
              name: 'PracticeDetail',
              params: { id: res.data.practiceId },
              state: { questions: res.data.questions }
          })
      }
      // Error is handled by request interceptor, but if we want specific handling:
  })
}

const startWrongPractice = () => {
    const payload = {
        mode: 'wrong',
        onlyUnmastered: wrongConfig.value.scope === 'unmastered'
    }
    if (wrongConfig.value.knowledgePointId) {
        payload.knowledgePointIds = [wrongConfig.value.knowledgePointId]
    }

    request.post('/practices/start', payload).then(res => {
        if (res.code === '200') {
            wrongDialogVisible.value = false
            router.push({
                name: 'PracticeDetail',
                params: { id: res.data.practiceId },
                state: { questions: res.data.questions }
            })
        }
    })
}
</script>

<style scoped>
.el-card {
    cursor: pointer;
    text-align: center;
    height: 150px;
}
.el-checkbox {
  margin-right: 20px;
  margin-bottom: 10px;
}
</style>
