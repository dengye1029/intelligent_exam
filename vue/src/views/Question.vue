<template>
  <div>
    <div style="margin-bottom: 20px">
      <el-input v-model="search" placeholder="按内容搜索" style="width: 200px; margin-right: 10px"></el-input>
      <el-button type="primary" @click="load">搜索</el-button>
      <el-button type="success" @click="handleAdd">新增题目</el-button>
    </div>

    <el-table :data="tableData" border stripe>
      <el-table-column prop="id" label="ID" width="50"></el-table-column>
      <el-table-column prop="content" label="题干"></el-table-column>
      <el-table-column prop="type" label="题型" width="100">
        <template #default="scope">
          <span v-if="scope.row.type === 'single'">单选题</span>
          <span v-else-if="scope.row.type === 'multi'">多选题</span>
          <span v-else-if="scope.row.type === 'judge'">判断题</span>
          <span v-else-if="scope.row.type === 'short'">简答题</span>
          <span v-else>{{ scope.row.type }}</span>
        </template>
      </el-table-column>
      <el-table-column prop="difficulty" label="难度" width="100"></el-table-column>
      <el-table-column prop="score" label="分值" width="80"></el-table-column>
      <el-table-column label="操作" width="180">
        <template #default="scope">
          <el-button size="small" @click="handleEdit(scope.row)">编辑</el-button>
          <el-button size="small" type="danger" @click="handleDelete(scope.row.id)">删除</el-button>
        </template>
      </el-table-column>
    </el-table>

    <div style="margin-top: 20px">
      <el-pagination
        v-model:current-page="currentPage"
        v-model:page-size="pageSize"
        :page-sizes="[5, 10, 20]"
        layout="total, sizes, prev, pager, next, jumper"
        :total="total"
        @size-change="load"
        @current-change="load"
      />
    </div>

    <el-dialog v-model="dialogVisible" title="题目信息" width="50%">
      <el-form :model="form" :rules="rules" ref="formRef" label-width="100px">
        <el-form-item label="题干" prop="content">
          <el-input type="textarea" v-model="form.content"></el-input>
        </el-form-item>
        
        <el-form-item label="科目" prop="knowledgePointId">
          <div style="display: flex; gap: 10px; width: 100%">
            <el-select 
              v-model="form.knowledgePointId" 
              placeholder="请选择知识点" 
              filterable 
              style="flex: 1"
            >
              <el-option 
                v-for="item in knowledgePoints" 
                :key="item.id" 
                :label="item.name" 
                :value="item.id"
              ></el-option>
            </el-select>
            <el-button type="primary" @click="kpDialogVisible = true">添加知识点</el-button>
          </div>
        </el-form-item>

        <el-form-item label="题型" prop="type">
          <el-select v-model="form.type">
            <el-option label="单选题" value="single"></el-option>
            <el-option label="多选题" value="multi"></el-option>
            <el-option label="判断题" value="judge"></el-option>
            <el-option label="简答题" value="short"></el-option>
          </el-select>
        </el-form-item>
        
        <!-- Dynamic Options -->
        <template v-if="form.type === 'single' || form.type === 'multi'">
          <el-form-item label="选项A" prop="optionA">
             <el-input v-model="form.optionA" placeholder="请输入选项A内容"></el-input>
          </el-form-item>
          <el-form-item label="选项B" prop="optionB">
             <el-input v-model="form.optionB" placeholder="请输入选项B内容"></el-input>
          </el-form-item>
          <el-form-item label="选项C" prop="optionC">
             <el-input v-model="form.optionC" placeholder="请输入选项C内容"></el-input>
          </el-form-item>
          <el-form-item label="选项D" prop="optionD">
             <el-input v-model="form.optionD" placeholder="请输入选项D内容"></el-input>
          </el-form-item>
        </template>

        <el-form-item label="答案" prop="answer">
          <!-- Single Choice -->
          <el-select v-if="form.type === 'single'" v-model="form.answer" placeholder="请选择正确选项">
            <el-option label="选项A" value="0"></el-option>
            <el-option label="选项B" value="1"></el-option>
            <el-option label="选项C" value="2"></el-option>
            <el-option label="选项D" value="3"></el-option>
          </el-select>

          <!-- Multiple Choice -->
          <el-select 
            v-else-if="form.type === 'multi'" 
            v-model="form.answerArr" 
            multiple 
            placeholder="请选择正确选项(可多选)"
            @change="$refs.formRef.validateField('answer')"
          >
            <el-option label="选项A" value="0"></el-option>
            <el-option label="选项B" value="1"></el-option>
            <el-option label="选项C" value="2"></el-option>
            <el-option label="选项D" value="3"></el-option>
          </el-select>

          <!-- Judge -->
          <el-radio-group v-else-if="form.type === 'judge'" v-model="form.answer">
            <el-radio label="正确">正确</el-radio>
            <el-radio label="错误">错误</el-radio>
          </el-radio-group>

          <!-- Short Answer -->
          <el-input v-else v-model="form.answer" type="textarea" placeholder="请输入参考答案关键词"></el-input>
        </el-form-item>
          <el-form-item label="难度" prop="difficulty">
          <el-rate v-model="form.difficulty" :max="5"></el-rate>
        </el-form-item>
        <el-form-item label="分值" prop="score">
           <el-input-number v-model="form.score"></el-input-number>
        </el-form-item>
        <el-form-item label="解析">
          <el-input type="textarea" v-model="form.analysis"></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="dialogVisible = false">取消</el-button>
          <el-button type="primary" @click="save">确定</el-button>
        </span>
      </template>
    </el-dialog>

    <!-- Knowledge Point Dialog -->
    <el-dialog v-model="kpDialogVisible" title="添加知识点" width="30%">
      <el-form :model="kpForm" ref="kpFormRef" :rules="kpRules">
        <el-form-item label="名称" prop="name" label-width="60px">
          <el-input v-model="kpForm.name" placeholder="请输入知识点名称"></el-input>
        </el-form-item>
        <el-form-item label="描述" prop="description" label-width="60px">
           <el-input type="textarea" v-model="kpForm.description"></el-input>
        </el-form-item>
      </el-form>
      <template #footer>
        <span class="dialog-footer">
          <el-button @click="kpDialogVisible = false">取消</el-button>
          <el-button type="primary" @click="saveKp">保存</el-button>
        </span>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import request from '@/utils/request'
import { ElMessage } from 'element-plus'

const tableData = ref([])
const knowledgePoints = ref([])
const total = ref(0)
const currentPage = ref(1)
const pageSize = ref(10)
const search = ref('')
const dialogVisible = ref(false)
const kpDialogVisible = ref(false)
const formRef = ref(null)
const kpFormRef = ref(null)

const form = reactive({
  id: null,
  content: '',
  knowledgePointId: null,
  type: '',
  optionsJson: '',
  answer: '',
  answerArr: [],
  analysis: '',
  difficulty: 1,
  score: 5,
  optionA: '',
  optionB: '',
  optionC: '',
  optionD: ''
})

const kpForm = reactive({
  name: '',
  description: ''
})

const kpRules = {
  name: [{ required: true, message: '请输入知识点名称', trigger: 'blur' }]
}

const validateAnswer = (rule, value, callback) => {
  if (form.type === 'multi') {
    if (!form.answerArr || form.answerArr.length < 2) {
      callback(new Error('多选题至少选择两个选项'))
    } else {
      callback()
    }
  } else if (form.type === 'short') {
     // 简答题答案非必填，或根据需求校验
     callback()
  } else {
    if (!form.answer) {
      callback(new Error('请输入/选择答案'))
    } else {
      callback()
    }
  }
}

const rules = {
  content: [{ required: true, message: '请输入题干', trigger: 'blur' }],
  type: [{ required: true, message: '请选择题型', trigger: 'change' }],
  answer: [{ required: true, validator: validateAnswer, trigger: 'change' }],
  optionA: [{ required: true, message: '请输入选项A', trigger: 'blur' }],
  optionB: [{ required: true, message: '请输入选项B', trigger: 'blur' }],
  optionC: [{ required: true, message: '请输入选项C', trigger: 'blur' }],
  optionD: [{ required: true, message: '请输入选项D', trigger: 'blur' }],
  difficulty: [{ required: true, message: '请选择难度', trigger: 'change' }],
  score: [{ required: true, message: '请输入分值', trigger: 'blur' }]
}

const load = () => {
  request.get('/questions', {
    params: {
      page: currentPage.value,
      pageSize: pageSize.value,
      content: search.value
    }
  }).then(res => {
    tableData.value = res.data.records
    total.value = res.data.total
  })
}

const handleAdd = () => {
  if (formRef.value) formRef.value.resetFields()
  form.id = null
  form.content = ''
  form.knowledgePointId = null
  form.type = 'single' // default
  form.optionsJson = ''
  form.answer = ''
  form.answerArr = []
  form.analysis = ''
  form.difficulty = 1
  form.score = 5
  form.optionA = ''
  form.optionB = ''
  form.optionC = ''
  form.optionD = ''
  dialogVisible.value = true
}

const handleEdit = (row) => {
  if (formRef.value) formRef.value.resetFields()
  Object.assign(form, row)
  
  // Parse JSON options if type is single/multi
  if ((form.type === 'single' || form.type === 'multi') && form.optionsJson) {
    try {
      const opts = JSON.parse(form.optionsJson)
      if (Array.isArray(opts) && opts.length >= 4) {
        form.optionA = opts[0]
        form.optionB = opts[1]
        form.optionC = opts[2]
        form.optionD = opts[3]
      }
    } catch (e) {
      console.error('Failed to parse optionsJson', e)
    }
  } else {
    form.optionA = ''
    form.optionB = ''
    form.optionC = ''
    form.optionD = ''
  }

  // Handle answerArr for multi
  if (form.type === 'multi' && form.answer) {
    try {
        form.answerArr = JSON.parse(form.answer)
    } catch (e) {
        form.answerArr = []
    }
  } else {
    form.answerArr = []
  }
  
  dialogVisible.value = true
}

const save = () => {
  formRef.value.validate((valid) => {
    if (valid) {
      // Merge options if single/multi
      if (form.type === 'single' || form.type === 'multi') {
        const opts = [form.optionA, form.optionB, form.optionC, form.optionD]
        form.optionsJson = JSON.stringify(opts)
      } else {
        form.optionsJson = null
      }
      
      // Merge answer for multi
      if (form.type === 'multi') {
          form.answer = JSON.stringify(form.answerArr)
      }

      const method = form.id ? 'put' : 'post'
      request[method]('/questions', form).then(res => {
        if (res.code === '200') {
          ElMessage.success('操作成功')
          dialogVisible.value = false
          load()
        } else {
          ElMessage.error(res.msg)
        }
      })
    }
  })
}

const handleDelete = (id) => {
  request.delete('/questions/' + id).then(res => {
    if (res.code === '200') {
      ElMessage.success('删除成功')
      load()
    } else {
      ElMessage.error(res.msg)
    }
  })
}

const loadKnowledgePoints = () => {
  request.get('/knowledge-points/all').then(res => {
    if (res.code === '200') {
      knowledgePoints.value = res.data
    }
  })
}

const saveKp = () => {
  kpFormRef.value.validate(valid => {
    if (valid) {
      request.post('/knowledge-points', kpForm).then(res => {
        if (res.code === '200') {
          ElMessage.success('添加知识点成功')
          kpDialogVisible.value = false
          kpForm.name = ''
          kpForm.description = ''
          loadKnowledgePoints() // Refresh list
        } else {
          ElMessage.error(res.msg)
        }
      })
    }
  })
}

onMounted(() => {
  load()
  loadKnowledgePoints()
})
</script>
