<template>
  <div class="supplier-management">
    <div class="page-header">
      <h2 class="page-title">{{ $t('pageTitle.supplierManagement') }}</h2>
      <div class="page-actions">
        <el-button type="primary" @click="handleAdd">
          <el-icon><Plus /></el-icon> {{ $t('supplier.addSupplier') }}
        </el-button>
      </div>
    </div>

    <el-card>
      <el-table :data="suppliers" v-loading="loading">
        <el-table-column prop="name" :label="$t('supplier.name')" min-width="150" />
        <el-table-column prop="contact_person" :label="$t('supplier.contactPerson')" width="100" />
        <el-table-column prop="phone" :label="$t('supplier.phone')" width="130" />
        <el-table-column prop="email" :label="$t('supplier.email')" width="180" />
        <el-table-column prop="categories" :label="$t('supplier.supplyCategories')" min-width="120">
          <template #default="{ row }">
            <el-tag v-for="cat in row.categories" :key="cat" size="small" style="margin-right: 4px">
              {{ cat }}
            </el-tag>
          </template>
        </el-table-column>
        <el-table-column :label="$t('common.actions')" width="200" fixed="right">
          <template #default="{ row }">
            <el-button size="small" @click="handleEdit(row)">{{ $t('button.edit') }}</el-button>
            <el-button size="small" type="danger" @click="handleDelete(row)">{{ $t('button.delete') }}</el-button>
          </template>
        </el-table-column>
      </el-table>

      <div class="pagination">
        <el-pagination
          v-model:current-page="currentPage"
          v-model:page-size="pageSize"
          :total="total"
          :page-sizes="[10, 20, 50]"
          layout="total, sizes, prev, pager, next"
          @size-change="loadSuppliers"
          @current-change="loadSuppliers"
        />
      </div>
    </el-card>

    <el-dialog v-model="dialogVisible" :title="dialogTitle" width="600px">
      <el-form ref="formRef" :model="form" :rules="rules" label-width="100px">
        <el-form-item :label="$t('supplier.name')" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item :label="$t('supplier.contactPerson')" prop="contact_person">
          <el-input v-model="form.contact_person" />
        </el-form-item>
        <el-form-item :label="$t('supplier.phone')" prop="phone">
          <el-input v-model="form.phone" />
        </el-form-item>
        <el-form-item :label="$t('supplier.email')">
          <el-input v-model="form.email" type="email" />
        </el-form-item>
        <el-form-item :label="$t('supplier.address')">
          <el-input v-model="form.address" />
        </el-form-item>
        <el-form-item :label="$t('supplier.supplyCategories')">
          <el-select v-model="form.categories" multiple :placeholder="$t('supplier.pleaseSelect')" style="width: 100%">
            <el-option :label="$t('supplier.baijiu')" value="白酒" />
            <el-option :label="$t('supplier.pijiu')" value="啤酒" />
            <el-option :label="$t('supplier.putaojiu')" value="葡萄酒" />
            <el-option :label="$t('supplier.yangjiu')" value="洋酒" />
            <el-option :label="$t('supplier.huangjiu')" value="黄酒" />
          </el-select>
        </el-form-item>
        <el-form-item :label="$t('supplier.bankAccount')">
          <el-input v-model="form.bank_account" />
        </el-form-item>
        <el-form-item :label="$t('supplier.taxId')">
          <el-input v-model="form.tax_id" />
        </el-form-item>
      </el-form>
      <template #footer>
        <el-button @click="dialogVisible = false">取消</el-button>
        <el-button type="primary" @click="handleSubmit">保存</el-button>
      </template>
    </el-dialog>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted } from 'vue'
import { ElMessage, ElMessageBox } from 'element-plus'
import { useI18n } from 'vue-i18n'
import { suppliersAPI } from '@/api'

const { t } = useI18n()

const suppliers = ref([])
const loading = ref(false)
const currentPage = ref(1)
const pageSize = ref(20)
const total = ref(0)
const dialogVisible = ref(false)
const dialogTitle = ref(t('supplier.addSupplier'))
const formRef = ref(null)

const form = reactive({
  name: '',
  contact_person: '',
  phone: '',
  email: '',
  address: '',
  categories: [],
  bank_account: '',
  tax_id: ''
})

const rules = {
  name: [{ required: true, message: t('supplier.nameRequired'), trigger: 'blur' }],
  contact_person: [{ required: true, message: t('supplier.contactPersonRequired'), trigger: 'blur' }],
  phone: [{ required: true, message: t('supplier.phoneRequired'), trigger: 'blur' }]
}

const loadSuppliers = async () => {
  loading.value = true
  try {
    const res = await suppliersAPI.getAll({
      skip: (currentPage.value - 1) * pageSize.value,
      limit: pageSize.value
    })
    console.log('Suppliers API response:', res)
    
    // Handle nested response structure
    let data = res
    if (res && res.data) {
      data = res.data
    }
    
    // Map the suppliers data correctly
    suppliers.value = Array.isArray(data.suppliers) ? data.suppliers :
                    Array.isArray(data.items) ? data.items :
                    Array.isArray(data) ? data : []
    total.value = data.total || data.totalCount || data.count || suppliers.value.length
  } catch (error) {
    console.error('Failed to load suppliers:', error)
    ElMessage.error(t('supplier.loadFailed'))
    suppliers.value = []
    total.value = 0
  } finally {
    loading.value = false
  }
}

const handleAdd = () => {
  dialogTitle.value = t('supplier.addSupplier')
  Object.keys(form).forEach(key => {
    if (Array.isArray(form[key])) form[key] = []
    else form[key] = ''
  })
  dialogVisible.value = true
}

const handleEdit = (row) => {
  dialogTitle.value = t('supplier.editSupplier')
  Object.assign(form, row)
  dialogVisible.value = true
}

const handleDelete = async (row) => {
  try {
    await ElMessageBox.confirm(t('supplier.confirmDelete'), t('common.warning'), { type: 'warning' })
    await suppliersAPI.delete(row._id)
    ElMessage.success(t('supplier.deleteSuccess'))
    loadSuppliers()
  } catch (error) {
    if (error !== 'cancel') ElMessage.error(t('common.deleteFailed'))
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return
  await formRef.value.validate(async (valid) => {
    if (!valid) return
    try {
      if (form._id) {
        await suppliersAPI.update(form._id, form)
        ElMessage.success(t('supplier.updateSuccess'))
      } else {
        await suppliersAPI.create(form)
        ElMessage.success(t('supplier.createSuccess'))
      }
      dialogVisible.value = false
      loadSuppliers()
    } catch (error) {
      ElMessage.error(t('common.operationFailed'))
    }
  })
}

onMounted(() => {
  loadSuppliers()
})
</script>

<style scoped lang="scss">
.supplier-management {
  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;
    h2 { margin: 0; }
  }
  .pagination {
    margin-top: 20px;
    display: flex;
    justify-content: flex-end;
  }
}
</style>
