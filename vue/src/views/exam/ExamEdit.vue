<template>
  <div class="exam-editor">
    <el-page-header :content="isEdit ? '编辑考试' : '新建考试'" @back="$router.back()" />
    
    <el-card style="margin-top: 20px; max-width: 800px">
        <el-form :model="exam" label-width="100px">
            <el-form-item label="考试名称">
                <el-input v-model="exam.name" />
            </el-form-item>
            <el-form-item label="关联试卷">
                <el-select v-model="exam.paperId" placeholder="请选择试卷" filterable remote :remote-method="searchPapers" :loading="loadingPapers">
                    <el-option v-for="item in papers" :key="item.id" :label="item.name" :value="item.id" />
                </el-select>
            </el-form-item>
            <el-form-item label="考试时间">
                <el-date-picker
                    v-model="timeRange"
                    type="datetimerange"
                    range-separator="至"
                    start-placeholder="开始时间"
                    end-placeholder="结束时间"
                    value-format="YYYY-MM-DD HH:mm:ss"
                />
            </el-form-item>
            <el-form-item label="需人工批改">
                <el-switch v-model="exam.needsManualGrading" :active-value="1" :inactive-value="0" />
            </el-form-item>
            <el-form-item label="目标班级">
                <el-select 
                    v-model="exam.targetClass" 
                    placeholder="请选择目标班级" 
                    filterable 
                    remote 
                    :remote-method="searchClasses" 
                    :loading="loadingClasses">
                    <el-option v-for="item in classes" :key="item.id" :label="item.name" :value="item.name" />
                </el-select>
            </el-form-item>
            <el-form-item>
                <el-button type="primary" @click="saveExam" :loading="saving">保存</el-button>
            </el-form-item>
        </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, watch } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import request from '@/utils/request'
import { ElMessage } from 'element-plus'

const route = useRoute()
const router = useRouter()
const isEdit = computed(() => !!route.params.id)

const exam = reactive({
    name: '',
    paperId: null,
    startTime: '',
    endTime: '',
    needsManualGrading: 0,
    targetClass: ''
})
const timeRange = ref([])
const saving = ref(false)
const papers = ref([])
const loadingPapers = ref(false)
const classes = ref([])
const loadingClasses = ref(false)

watch(timeRange, (val) => {
    if (val && val.length === 2) {
        exam.startTime = val[0]
        exam.endTime = val[1]
    } else {
        exam.startTime = ''
        exam.endTime = ''
    }
})

const loadExam = () => {
    if (!isEdit.value) {
        // Load initial lists for create mode
        searchPapers('')
        searchClasses('')
        return
    }
    request.get(`/exams/${route.params.id}`).then(res => {
        if (res.code === '200') {
            Object.assign(exam, res.data)
            if (exam.startTime && exam.endTime) {
                timeRange.value = [exam.startTime, exam.endTime]
            }
            // Load the selected paper details to show in select
            if (exam.paperId) {
                searchPapers('')
            }
            // Load classes to show selected
            searchClasses('')
        }
    })
}

const searchClasses = (query) => {
    loadingClasses.value = true
    request.get('/classes/my', {
        params: {
            page: 1,
            pageSize: 50, // Load enough classes
            name: query
        }
    }).then(res => {
        if (res.code === '200') {
            classes.value = res.data.records
        }
    }).finally(() => {
        loadingClasses.value = false
    })
}

const searchPapers = (query) => {
    loadingPapers.value = true
    request.get('/papers', {
        params: {
            page: 1,
            pageSize: 20,
            name: query,
            status: 1 // Only load published papers
        }
    }).then(res => {
        if (res.code === '200') {
            papers.value = res.data.records
        }
    }).finally(() => {
        loadingPapers.value = false
    })
}

const saveExam = () => {
    if (!exam.name || !exam.paperId || !exam.startTime || !exam.endTime) {
        ElMessage.warning('请填写完整信息')
        return
    }
    
    // Calculate duration
    const start = new Date(exam.startTime)
    const end = new Date(exam.endTime)
    exam.durationMinutes = Math.floor((end - start) / 1000 / 60)

    saving.value = true
    const method = isEdit.value ? request.put : request.post
    const url = '/exams'
    
    // Ensure ID is passed if update
    const payload = { ...exam }
    if (isEdit.value) payload.id = route.params.id

    method(url, payload).then(res => {
        if (res.code === '200') {
            ElMessage.success('保存成功')
            router.push('/exams')
        }
    }).finally(() => saving.value = false)
}

onMounted(() => {
    loadExam()
    searchPapers('')
})
</script>
