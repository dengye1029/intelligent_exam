<template>
  <div class="paper-editor">
    <el-page-header :content="isEdit ? '编辑试卷' : '新建试卷'" @back="$router.back()" />
    
    <div class="main-content">
        <!-- Left: Basic Info -->
        <el-card class="info-card">
            <template #header>基本信息</template>
            <el-form :model="paper" label-width="80px">
                <el-form-item label="试卷名称">
                    <el-input v-model="paper.name" />
                </el-form-item>
                <el-form-item label="科目">
                    <el-input v-model="paper.course" />
                </el-form-item>
                <el-form-item label="时长(分)">
                    <el-input-number v-model="paper.durationMinutes" :min="1" />
                </el-form-item>
                <el-form-item label="描述">
                    <el-input v-model="paper.description" type="textarea" />
                </el-form-item>
                <el-form-item label="总分">
                    <div class="total-score">{{ calculatedTotalScore }}</div>
                </el-form-item>
                <el-form-item>
                    <el-button type="primary" @click="savePaper" :loading="saving">保存</el-button>
                </el-form-item>
            </el-form>
        </el-card>

        <!-- Right: Question List -->
        <el-card class="question-card">
            <template #header>
                <div class="q-header">
                    <span>试题列表</span>
                    <el-button type="primary" size="small" @click="showBank = true">从题库添加</el-button>
                </div>
            </template>
            
            <el-empty v-if="questions.length === 0" description="暂无试题，请添加" />
            
            <div v-else class="question-list">
                <div v-for="(q, index) in questions" :key="index" class="question-item">
                    <div class="q-info">
                        <span class="q-index">{{ index + 1 }}.</span>
                        <span class="q-type">[{{ getTypeName(q.type) }}]</span>
                        <span class="q-content">{{ q.content }}</span>
                    </div>
                    <div class="q-settings">
                        <span class="label">分值:</span>
                        <el-input-number v-model="q.score" size="small" :min="1" style="width: 100px" />
                        <el-button type="danger" link @click="removeQuestion(index)">移除</el-button>
                    </div>
                </div>
            </div>
        </el-card>
    </div>

    <!-- Question Bank Dialog -->
    <el-dialog v-model="showBank" title="题库选择" width="70%">
        <div class="bank-filter">
            <el-input v-model="bankSearch" placeholder="搜索题目" style="width: 200px; margin-right: 10px" @keyup.enter="loadBank" />
            <el-select v-model="bankType" placeholder="题型" clearable style="width: 120px; margin-right: 10px">
                <el-option label="单选题" value="single" />
                <el-option label="多选题" value="multi" />
                <el-option label="判断题" value="judge" />
                <el-option label="简答题" value="short" />
            </el-select>
            <el-button @click="loadBank">搜索</el-button>
        </div>
        
        <el-table :data="bankQuestions" border stripe style="margin-top: 10px" @selection-change="handleSelectionChange" row-key="id" ref="bankTable">
            <el-table-column type="selection" width="55" :reserve-selection="true" />
            <el-table-column prop="content" label="题目" show-overflow-tooltip />
            <el-table-column prop="type" label="题型" width="100">
                <template #default="scope">{{ getTypeName(scope.row.type) }}</template>
            </el-table-column>
            <el-table-column prop="difficulty" label="难度" width="80">
                <template #default="scope">{{ scope.row.difficulty }}</template>
            </el-table-column>
        </el-table>
        
        <el-pagination
            v-model:current-page="bankPage"
            v-model:page-size="bankSize"
            :total="bankTotal"
            layout="total, prev, pager, next"
            style="margin-top: 10px; justify-content: flex-end"
            @current-change="loadBank"
        />

        <template #footer>
            <span class="dialog-footer">
                <el-button @click="showBank = false">取消</el-button>
                <el-button type="primary" @click="addSelectedQuestions">添加选定 ({{ selectedBankQuestions.length }})</el-button>
            </span>
        </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import request from '@/utils/request'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const isEdit = computed(() => !!route.params.id)

const paper = reactive({
    name: '',
    course: '',
    durationMinutes: 90,
    description: '',
    totalScore: 0
})
const questions = ref([])
const saving = ref(false)

const showBank = ref(false)
const bankQuestions = ref([])
const bankSearch = ref('')
const bankType = ref('')
const bankPage = ref(1)
const bankSize = ref(10)
const bankTotal = ref(0)
const selectedBankQuestions = ref([])

const calculatedTotalScore = computed(() => {
    return questions.value.reduce((sum, q) => sum + (q.score || 0), 0)
})

const getTypeName = (type) => {
    const map = { single: '单选题', multi: '多选题', judge: '判断题', short: '简答题' }
    return map[type] || type
}

const loadPaper = () => {
    if (!isEdit.value) return
    request.get(`/papers/${route.params.id}`).then(res => {
        if (res.code === '200') {
            const data = res.data
            Object.assign(paper, data.paper)
            questions.value = data.questions.map(q => ({
                id: q.questionId, // Important: map to questionId for consistency
                content: q.content,
                type: q.type,
                score: q.score,
                // other fields if needed
            }))
        }
    })
}

const loadBank = () => {
    request.get('/questions', {
        params: {
            page: bankPage.value,
            pageSize: bankSize.value,
            content: bankSearch.value,
            type: bankType.value
        }
    }).then(res => {
        bankQuestions.value = res.data.records
        bankTotal.value = res.data.total
    })
}

const handleSelectionChange = (val) => {
    selectedBankQuestions.value = val
}

const addSelectedQuestions = () => {
    selectedBankQuestions.value.forEach(q => {
        // Avoid duplicates
        if (!questions.value.find(existing => existing.id === q.id)) {
            questions.value.push({
                ...q,
                score: q.score || 5 // Default score
            })
        }
    })
    showBank.value = false
    selectedBankQuestions.value = []
    // Clear selection in table if needed
}

const removeQuestion = (index) => {
    questions.value.splice(index, 1)
}

const savePaper = () => {
    if (!paper.name) {
        ElMessage.warning('请输入试卷名称')
        return
    }
    if (questions.value.length === 0) {
        ElMessage.warning('请添加试题')
        return
    }

    paper.totalScore = calculatedTotalScore.value
    
    // Prepare DTO
    const payload = {
        paper: { ...paper },
        questions: questions.value.map((q, index) => ({
            questionId: q.id,
            score: q.score,
            displayOrder: index + 1
        }))
    }
    
    if (isEdit.value) {
        payload.paper.id = route.params.id // Ensure ID is present
        saving.value = true
        request.put('/papers', payload).then(res => {
            if (res.code === '200') {
                ElMessage.success('保存成功')
                router.push('/papers')
            }
        }).finally(() => saving.value = false)
    } else {
        saving.value = true
        request.post('/papers', payload).then(res => {
            if (res.code === '200') {
                ElMessage.success('创建成功')
                router.push('/papers')
            }
        }).finally(() => saving.value = false)
    }
}

onMounted(() => {
    loadPaper()
    loadBank()
})
</script>

<style scoped>
.paper-editor {
    height: 100%;
}
.main-content {
    display: flex;
    gap: 20px;
    margin-top: 20px;
}
.info-card {
    width: 350px;
    flex-shrink: 0;
    height: fit-content;
}
.question-card {
    flex-grow: 1;
}
.total-score {
    font-size: 20px;
    font-weight: bold;
    color: #409EFF;
}
.q-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.question-list {
    display: flex;
    flex-direction: column;
    gap: 15px;
}
.question-item {
    border: 1px solid #eee;
    padding: 15px;
    border-radius: 4px;
    display: flex;
    justify-content: space-between;
    align-items: center;
}
.q-info {
    display: flex;
    align-items: center;
    gap: 10px;
    flex-grow: 1;
}
.q-index {
    font-weight: bold;
}
.q-type {
    color: #909399;
    font-size: 12px;
}
.q-content {
    font-size: 14px;
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    max-width: 500px;
}
.q-settings {
    display: flex;
    align-items: center;
    gap: 10px;
}
.label {
    font-size: 12px;
    color: #666;
}
.bank-filter {
    display: flex;
    align-items: center;
}
</style>
