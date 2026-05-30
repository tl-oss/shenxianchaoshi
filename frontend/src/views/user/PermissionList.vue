<template>
  <div class="permission-list-wrapper">
    <div class="table-card">
      <div class="table-header">
        <div class="table-title">
          <el-icon><Lock /></el-icon>
          <span>权限管理</span>
        </div>
        <el-button type="primary" @click="handleAdd">
          <el-icon><Plus /></el-icon>
          新增权限
        </el-button>
      </div>

      <el-table
        :data="tableData"
        v-loading="loading"
        border
        row-key="id"
        default-expand-all
        :tree-props="{ children: 'children', hasChildren: 'hasChildren' }"
      >
        <el-table-column prop="name" label="权限名称" min-width="200">
          <template #default="{ row }">
            <div class="permission-name">
              <el-icon v-if="row.type === 1"><Menu /></el-icon>
              <el-icon v-else><Key /></el-icon>
              <span>{{ row.name }}</span>
            </div>
          </template>
        </el-table-column>
        <el-table-column prop="code" label="权限标识" width="180" />
        <el-table-column label="类型" width="100" align="center">
          <template #default="{ row }">
            <el-tag size="small" :type="row.type === 1 ? 'primary' : 'success'">
              {{ row.type === 1 ? '菜单' : '按钮' }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column prop="path" label="路由路径" width="180" />
        <el-table-column prop="icon" label="图标" width="80" align="center">
          <template #default="{ row }">
            <el-icon v-if="row.icon"><component :is="row.icon" /></el-icon>
            <span v-else>-</span>
          </template>
        </el-table-column>
        <el-table-column prop="sort" label="排序" width="80" align="center" />
        <el-table-column label="状态" width="80" align="center">
          <template #default="{ row }">
            <StatusTag :status="row.status" type="status" />
          </template>
        </el-table-column>
        <el-table-column label="操作" width="200" fixed="right" align="center">
          <template #default="{ row }">
            <el-button type="primary" link size="small" @click="handleAddChild(row)">
              <el-icon><Plus /></el-icon>
              子权限
            </el-button>
            <el-button type="primary" link size="small" @click="handleEdit(row)">
              <el-icon><Edit /></el-icon>
              编辑
            </el-button>
            <el-button type="danger" link size="small" @click="handleDelete(row)">
              <el-icon><Delete /></el-icon>
              删除
            </el-button>
          </template>
        </el-table-column>
      </el-table>
    </div>

    <el-dialog
      v-model="dialogVisible"
      :title="dialogTitle"
      width="500px"
      :close-on-click-modal="false"
    >
      <el-form ref="formRef" :model="formData" :rules="formRules" label-width="100px">
        <el-form-item label="上级权限">
          <el-cascader
            v-model="formData.parentId"
            :options="permissionOptions"
            :props="{ value: 'id', label: 'name', children: 'children', checkStrictly: true }"
            placeholder="请选择上级权限（不选则为顶级）"
            clearable
            style="width: 100%"
          />
        </el-form-item>
        <el-form-item label="权限名称" prop="name">
          <el-input v-model="formData.name" placeholder="请输入权限名称" />
        </el-form-item>
        <el-form-item label="权限标识" prop="code">
          <el-input v-model="formData.code" placeholder="请输入权限标识，如：user:list" />
        </el-form-item>
        <el-form-item label="权限类型" prop="type">
          <el-radio-group v-model="formData.type">
            <el-radio :value="1">菜单</el-radio>
            <el-radio :value="2">按钮</el-radio>
          </el-radio-group>
        </el-form-item>
        <el-form-item label="路由路径" v-if="formData.type === 1">
          <el-input v-model="formData.path" placeholder="请输入路由路径" />
        </el-form-item>
        <el-form-item label="图标" v-if="formData.type === 1">
          <el-input v-model="formData.icon" placeholder="请输入图标名称" />
        </el-form-item>
        <el-form-item label="排序">
          <el-input-number v-model="formData.sort" :min="0" style="width: 100%" />
        </el-form-item>
        <el-form-item label="状态">
          <el-switch
            v-model="formData.status"
            :active-value="1"
            :inactive-value="0"
            active-text="启用"
            inactive-text="禁用"
          />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" :loading="submitting" @click="handleSubmit">确定</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { Plus, Edit, Delete, Lock, Menu, Key } from '@element-plus/icons-vue'
import StatusTag from '@/components/StatusTag.vue'
import {
  getPermissionList,
  createPermission,
  updatePermission,
  deletePermission
} from '@/api/user'

const loading = ref(false)
const submitting = ref(false)
const tableData = ref([])
const permissionOptions = ref([])
const dialogVisible = ref(false)
const formRef = ref(null)
const isEdit = ref(false)

const formData = reactive({
  id: '',
  parentId: [],
  name: '',
  code: '',
  type: 1,
  path: '',
  icon: '',
  sort: 0,
  status: 1
})

const formRules = {
  name: [{ required: true, message: '请输入权限名称', trigger: 'blur' }],
  code: [{ required: true, message: '请输入权限标识', trigger: 'blur' }],
  type: [{ required: true, message: '请选择权限类型', trigger: 'change' }]
}

const dialogTitle = computed(() => isEdit.value ? '编辑权限' : '新增权限')

const getList = async () => {
  loading.value = true
  try {
    const res = await getPermissionList({ page: 1, size: 1000 })
    tableData.value = res.data.list || []
    permissionOptions.value = res.data.list || []
  } catch (error) {
    console.error('Get permission list error:', error)
  } finally {
    loading.value = false
  }
}

const resetForm = () => {
  formData.id = ''
  formData.parentId = []
  formData.name = ''
  formData.code = ''
  formData.type = 1
  formData.path = ''
  formData.icon = ''
  formData.sort = 0
  formData.status = 1
  formRef.value?.resetFields()
}

const handleAdd = () => {
  isEdit.value = false
  resetForm()
  dialogVisible.value = true
}

const handleAddChild = (row) => {
  isEdit.value = false
  resetForm()
  formData.parentId = [row.id]
  dialogVisible.value = true
}

const handleEdit = (row) => {
  isEdit.value = true
  formData.id = row.id
  formData.parentId = row.parentId ? [row.parentId] : []
  formData.name = row.name
  formData.code = row.code
  formData.type = row.type
  formData.path = row.path
  formData.icon = row.icon
  formData.sort = row.sort
  formData.status = row.status
  dialogVisible.value = true
}

const handleSubmit = async () => {
  if (!formRef.value) return
  try {
    await formRef.value.validate()
    submitting.value = true
    const data = {
      ...formData,
      parentId: Array.isArray(formData.parentId) && formData.parentId.length > 0
        ? formData.parentId[formData.parentId.length - 1]
        : 0
    }
    if (isEdit.value) {
      await updatePermission(formData.id, data)
      ElMessage.success('编辑成功')
    } else {
      await createPermission(data)
      ElMessage.success('新增成功')
    }
    dialogVisible.value = false
    getList()
  } catch (error) {
    if (error.message !== 'cancel') {
      ElMessage.error(error.message || '操作失败')
    }
  } finally {
    submitting.value = false
  }
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(
      row.children?.length > 0
        ? '该权限下有子权限，确定要删除吗？将同时删除所有子权限！'
        : '确定要删除该权限吗？',
      '警告',
      {
        confirmButtonText: '确定',
        cancelButtonText: '取消',
        type: 'warning'
      }
    )
    await deletePermission(row.id)
    ElMessage.success('删除成功')
    getList()
  } catch (error) {
    if (error.message !== 'cancel') {
      ElMessage.error('删除失败')
    }
  }
}

onMounted(() => {
  getList()
})
</script>

<style lang="scss" scoped>
.permission-list-wrapper {
  .table-card {
    background: #fff;
    padding: 20px;
    border-radius: 8px;
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.06);

    .table-header {
      display: flex;
      justify-content: space-between;
      align-items: center;
      margin-bottom: 16px;

      .table-title {
        display: flex;
        align-items: center;
        gap: 8px;
        font-size: 16px;
        font-weight: 600;
        color: #333;

        .el-icon {
          color: #67c23a;
          font-size: 20px;
        }
      }
    }
  }

  .permission-name {
    display: flex;
    align-items: center;
    gap: 8px;

    .el-icon {
      color: #409eff;
    }
  }
}
</style>
