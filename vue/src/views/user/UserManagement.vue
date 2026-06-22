<template>
  <div class="user-management-container">
    <div class="page-header">
      <h2 class="page-title">角色管理</h2>
      <el-button type="primary" @click="handleAdd">
        <el-icon><Plus /></el-icon> 新增账号
      </el-button>
    </div>

    <el-card class="box-card" shadow="hover">
      <el-tabs v-model="activeTab" @tab-change="handleTabChange" class="role-tabs">
        <el-tab-pane label="教师管理" name="teacher">
          <template #label>
            <span class="custom-tabs-label">
              <el-icon><Avatar /></el-icon>
              <span>教师账号</span>
            </span>
          </template>
        </el-tab-pane>
        <el-tab-pane label="学生管理" name="student">
          <template #label>
            <span class="custom-tabs-label">
              <el-icon><UserFilled /></el-icon>
              <span>学生账号</span>
            </span>
          </template>
        </el-tab-pane>
      </el-tabs>

      <div class="filter-container">
        <el-input
          v-model="searchQuery.username"
          placeholder="搜索用户名"
          style="width: 200px;"
          class="filter-item"
          clearable
          @clear="handleFilter"
          @keyup.enter="handleFilter"
        >
          <template #prefix>
            <el-icon><Search /></el-icon>
          </template>
        </el-input>
        <el-input
          v-model="searchQuery.name"
          placeholder="搜索姓名"
          style="width: 200px;"
          class="filter-item"
          clearable
          @clear="handleFilter"
          @keyup.enter="handleFilter"
        >
          <template #prefix>
             <el-icon><User /></el-icon>
          </template>
        </el-input>
        <el-button type="primary" class="filter-item" @click="handleFilter">
          查询
        </el-button>
        <el-button class="filter-item" @click="resetFilter">
          重置
        </el-button>
      </div>

      <el-table
        v-loading="listLoading"
        :data="list"
        style="width: 100%"
        border
        stripe
        highlight-current-row
      >
        <el-table-column label="ID" prop="id" width="80" align="center" />
        <el-table-column label="用户名" prop="username" min-width="120" align="center" />
        <el-table-column label="姓名" prop="name" min-width="120" align="center" />
        <el-table-column v-if="activeTab === 'student'" label="班级" prop="className" min-width="120" align="center">
          <template #default="{ row }">
            <el-tag v-if="row && row.className" type="success" size="small">{{ row.className }}</el-tag>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column label="联系电话" prop="phone" min-width="120" align="center">
          <template #default="{ row }">
            {{ row && row.phone ? row.phone : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="创建时间" prop="createdAt" min-width="160" align="center">
          <template #default="{ row }">
            {{ row && row.createdAt ? formatDate(row.createdAt) : '-' }}
          </template>
        </el-table-column>
        <el-table-column label="操作" align="center" width="200" fixed="right">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleEdit(row)">
              <el-icon><Edit /></el-icon> 编辑
            </el-button>
            <el-popconfirm
              title="确定要删除该账号吗？此操作不可恢复。"
              confirm-button-text="删除"
              cancel-button-text="取消"
              confirm-button-type="danger"
              @confirm="handleDelete(row)"
            >
              <template #reference>
                <el-button type="danger" link size="small">
                  <el-icon><Delete /></el-icon> 删除
                </el-button>
              </template>
            </el-popconfirm>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination-container">
        <el-pagination
          v-model:current-page="listQuery.page"
          v-model:page-size="listQuery.pageSize"
          :page-sizes="[10, 20, 30, 50]"
          :total="total"
          layout="total, sizes, prev, pager, next, jumper"
          @size-change="handleSizeChange"
          @current-change="handleCurrentChange"
          background
        />
      </div>
    </el-card>

    <!-- Dialog -->
    <el-dialog
      :title="textMap[dialogStatus]"
      v-model="dialogFormVisible"
      width="500px"
      destroy-on-close
      :close-on-click-modal="false"
    >
      <el-form
        ref="dataFormRef"
        :model="temp"
        :rules="rules"
        label-position="right"
        label-width="100px"
        class="role-form"
      >
        <el-form-item label="角色类型" prop="role">
          <el-radio-group v-model="temp.role" :disabled="dialogStatus === 'update'">
            <el-radio-button label="teacher">教师</el-radio-button>
            <el-radio-button label="student">学生</el-radio-button>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="用户名" prop="username">
          <el-input v-model="temp.username" placeholder="请输入用户名" />
        </el-form-item>
        <el-form-item v-if="dialogStatus === 'create'" label="密码" prop="password">
          <el-input v-model="temp.password" type="password" show-password placeholder="请输入初始密码" />
        </el-form-item>
        <el-form-item label="姓名" prop="name">
          <el-input v-model="temp.name" placeholder="请输入真实姓名" />
        </el-form-item>
        <el-form-item v-if="temp.role === 'student'" label="所属班级" prop="className">
          <el-select v-model="temp.className" placeholder="请选择班级 (可选)" style="width: 100%" clearable>
            <el-option
              v-for="item in classList"
              :key="item.id"
              :label="item.name"
              :value="item.name"
            />
          </el-select>
        </el-form-item>
        <el-form-item label="联系电话" prop="phone">
          <el-input v-model="temp.phone" placeholder="请输入联系电话" />
        </el-form-item>
      </el-form>
      <template #footer>
        <div class="dialog-footer">
          <el-button @click="dialogFormVisible = false" :disabled="dialogLoading">取消</el-button>
          <el-button type="primary" @click="dialogStatus === 'create' ? createData() : updateData()" :loading="dialogLoading">
            确认
          </el-button>
        </div>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, nextTick } from 'vue'
import { ElMessage } from 'element-plus'
import { Plus, Search, Edit, Delete, User, UserFilled, Avatar } from '@element-plus/icons-vue'
import request from '@/utils/request'

const list = ref([])
const total = ref(0)
const listLoading = ref(true)
const activeTab = ref('teacher')
const dialogFormVisible = ref(false)
const dialogStatus = ref('')
const dialogLoading = ref(false)
const textMap = {
  update: '编辑账号信息',
  create: '新增账号'
}

const listQuery = reactive({
  page: 1,
  pageSize: 10,
  username: undefined,
  name: undefined,
  role: 'teacher'
})

const searchQuery = reactive({
  username: '',
  name: ''
})

const temp = reactive({
  id: undefined,
  username: '',
  password: '',
  name: '',
  role: 'teacher',
  className: '',
  phone: ''
})

const dataFormRef = ref(null)

const rules = {
  role: [{ required: true, message: '请选择角色类型', trigger: 'change' }],
  username: [
    { required: true, message: '请输入用户名', trigger: 'blur' },
    { pattern: /^[a-zA-Z0-9_]{4,20}$/, message: '用户名需为4-20位字母、数字或下划线', trigger: 'blur' }
  ],
  password: [{ required: true, message: '请输入密码', trigger: 'blur' }],
  name: [{ required: true, message: '请输入姓名', trigger: 'blur' }],
  className: [{ required: false, message: '请选择班级', trigger: 'change' }]
}

const getList = async () => {
  listLoading.value = true
  try {
    const res = await request.get('/admin/users', {
      params: {
        page: listQuery.page,
        pageSize: listQuery.pageSize,
        username: listQuery.username,
        name: listQuery.name,
        role: activeTab.value
      }
    })
    if (res.code === '200') {
      list.value = res.data.records
      total.value = res.data.total
    }
  } catch (error) {
    console.error(error)
  } finally {
    listLoading.value = false
  }
}

const handleTabChange = (tabName) => {
  listQuery.role = tabName
  listQuery.page = 1
  handleFilter()
}

const handleFilter = () => {
  listQuery.page = 1
  listQuery.username = searchQuery.username
  listQuery.name = searchQuery.name
  getList()
}

const resetFilter = () => {
  searchQuery.username = ''
  searchQuery.name = ''
  handleFilter()
}

const handleSizeChange = (val) => {
  listQuery.pageSize = val
  getList()
}

const handleCurrentChange = (val) => {
  listQuery.page = val
  getList()
}

const resetTemp = () => {
  temp.id = undefined
  temp.username = ''
  temp.password = ''
  temp.name = ''
  temp.role = activeTab.value
  temp.className = ''
  temp.phone = ''
}

const handleAdd = () => {
  resetTemp()
  dialogStatus.value = 'create'
  dialogFormVisible.value = true
  nextTick(() => {
    dataFormRef.value?.clearValidate()
  })
}

const handleEdit = (row) => {
  temp.id = row.id
  temp.username = row.username
  temp.password = '' // Don't show password
  temp.name = row.name
  temp.role = row.role
  temp.className = row.className
  temp.phone = row.phone
  dialogStatus.value = 'update'
  dialogFormVisible.value = true
  nextTick(() => {
    dataFormRef.value?.clearValidate()
  })
}

const createData = () => {
  dataFormRef.value.validate(async (valid) => {
    if (valid) {
      dialogLoading.value = true
      try {
        const res = await request.post('/auth/register', temp)
        if (res.code === '200') {
          list.value.unshift(res.data)
          dialogFormVisible.value = false
          ElMessage.success('创建成功')
          getList()
        }
      } catch (error) {
        console.error(error)
        ElMessage.error(error.message || '创建失败')
      } finally {
        dialogLoading.value = false
      }
    }
  })
}

const updateData = () => {
  dataFormRef.value.validate(async (valid) => {
    if (valid) {
      dialogLoading.value = true
      const tempData = { ...temp }
      try {
        const res = await request.put(`/admin/users/${tempData.id}`, tempData)
        if (res.code === '200') {
          dialogFormVisible.value = false
          ElMessage.success('更新成功')
          getList()
        }
      } catch (error) {
        console.error(error)
        ElMessage.error(error.message || '更新失败')
      } finally {
        dialogLoading.value = false
      }
    }
  })
}

const handleDelete = async (row) => {
  try {
    const res = await request.delete(`/admin/users/${row.id}`)
    if (res.code === '200') {
      ElMessage.success('删除成功')
      getList()
    }
  } catch (error) {
    console.error(error)
  }
}

const formatDate = (dateStr) => {
  if (!dateStr) return '-'
  const date = new Date(dateStr)
  return date.toLocaleString()
}

const classList = ref([])

const getClasses = async () => {
  try {
    const res = await request.get('/classes/all')
    if (res.code === '200') {
      classList.value = res.data
    }
  } catch (error) {
    console.error(error)
  }
}

onMounted(() => {
  getList()
  getClasses()
})
</script>

<style scoped>
.user-management-container {
  padding: 24px;
  background-color: #f0f2f5;
  min-height: calc(100vh - 84px);
}

.page-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
}

.page-title {
  font-size: 24px;
  color: #1f2f3d;
  margin: 0;
  font-weight: 600;
}

.box-card {
  border-radius: 8px;
  border: none;
  box-shadow: 0 1px 2px 0 rgba(0, 0, 0, 0.05);
}

.role-tabs :deep(.el-tabs__nav-wrap::after) {
  height: 1px;
  background-color: #e4e7ed;
}

.custom-tabs-label {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 15px;
}

.filter-container {
  padding: 16px 0;
  display: flex;
  gap: 12px;
  align-items: center;
  margin-bottom: 8px;
}

.pagination-container {
  margin-top: 24px;
  display: flex;
  justify-content: flex-end;
}

.dialog-footer {
  text-align: right;
}

.role-form {
  padding: 0 20px;
}

:deep(.el-table th.el-table__cell) {
  background-color: #f5f7fa;
  color: #606266;
  font-weight: 600;
}

:deep(.el-dialog) {
  border-radius: 8px;
  overflow: hidden;
}

:deep(.el-dialog__header) {
  margin-right: 0;
  background-color: #f8f9fa;
  padding: 20px;
  border-bottom: 1px solid #e4e7ed;
}

:deep(.el-dialog__title) {
  font-size: 18px;
  font-weight: 600;
  color: #303133;
}

:deep(.el-dialog__body) {
  padding: 30px 20px;
}

:deep(.el-dialog__footer) {
  padding: 15px 20px;
  background-color: #f8f9fa;
  border-top: 1px solid #e4e7ed;
}
</style>
