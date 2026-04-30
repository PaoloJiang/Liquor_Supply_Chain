<template>
  <div class="product-form">
    <div class="page-header">
      <h2 class="page-title">{{ isEdit ? $t('product.editProduct') : $t('product.addProduct') }}</h2>
      <div class="page-actions">
        <el-button @click="handleBack">{{ $t('common.back') }}</el-button>
      </div>
    </div>

    <el-card>
      <el-form ref="formRef" :model="form" :rules="rules" label-width="120px">
        <el-form-item :label="$t('product.code')" prop="product_code">
          <el-input v-model="form.product_code" :disabled="isEdit" />
        </el-form-item>
        <el-form-item :label="$t('product.name')" prop="name">
          <el-input v-model="form.name" />
        </el-form-item>
        <el-form-item :label="$t('product.nameEn')" prop="name_en">
          <el-input v-model="form.name_en" />
        </el-form-item>
        <el-form-item :label="$t('product.category')" prop="category">
          <el-select v-model="form.category" :placeholder="$t('product.selectCategory')">
            <el-option :label="$t('supplier.baijiu')" value="白酒" />
            <el-option :label="$t('supplier.pijiu')" value="啤酒" />
            <el-option :label="$t('supplier.putaojiu')" value="葡萄酒" />
            <el-option :label="$t('supplier.yangjiu')" value="洋酒" />
            <el-option :label="$t('supplier.huangjiu')" value="黄酒" />
          </el-select>
        </el-form-item>
        <el-form-item :label="$t('product.brand')" prop="brand">
          <el-input v-model="form.brand" />
        </el-form-item>
        <el-form-item :label="$t('product.origin')" prop="origin">
          <el-input v-model="form.origin" />
        </el-form-item>
        <el-form-item :label="$t('product.alcoholContent')" prop="alcohol_content">
          <el-input-number v-model="form.alcohol_content" :min="0" :max="100" />
        </el-form-item>
        <el-form-item :label="$t('product.specification')" prop="specification">
          <el-input v-model="form.specification" :placeholder="$t('product.specPlaceholder')" />
        </el-form-item>
        <el-form-item :label="$t('product.unitPrice')" prop="unit_price">
          <el-input-number v-model="form.unit_price" :min="0" :precision="2" />
        </el-form-item>
        <el-form-item :label="$t('product.costPrice')" prop="cost_price">
          <el-input-number v-model="form.cost_price" :min="0" :precision="2" />
        </el-form-item>
        <el-form-item :label="$t('supplier.name')" prop="supplier">
          <el-input v-model="form.supplier" />
        </el-form-item>
        <el-form-item :label="$t('product.description')" prop="description">
          <el-input v-model="form.description" type="textarea" rows="3" />
        </el-form-item>
        <el-form-item>
          <el-button type="primary" @click="handleSubmit" :loading="loading">
            {{ $t('button.save') }}
          </el-button>
          <el-button @click="handleBack">{{ $t('button.cancel') }}</el-button>
        </el-form-item>
      </el-form>
    </el-card>
  </div>
</template>

<script setup>
import { ref, reactive, onMounted, computed } from 'vue'
import { useRouter, useRoute } from 'vue-router'
import { useI18n } from 'vue-i18n'
import { ElMessage } from 'element-plus'
import { productsAPI } from '@/api'

const router = useRouter()
const route = useRoute()
const { t } = useI18n()

const formRef = ref(null)
const loading = ref(false)
const isEdit = computed(() => !!route.query.id)

const form = reactive({
  product_code: '',
  name: '',
  name_en: '',
  category: '',
  brand: '',
  origin: '',
  alcohol_content: 0,
  specification: '',
  unit_price: 0,
  cost_price: 0,
  supplier: '',
  description: ''
})

const rules = {
  product_code: [{ required: true, message: () => t('product.enterCode'), trigger: 'blur' }],
  name: [{ required: true, message: () => t('product.enterName'), trigger: 'blur' }],
  category: [{ required: true, message: () => t('product.selectCategory'), trigger: 'change' }],
  brand: [{ required: true, message: () => t('product.enterBrand'), trigger: 'blur' }],
  unit_price: [{ required: true, message: () => t('product.enterPrice'), trigger: 'blur' }]
}

const loadProduct = async () => {
  if (!isEdit.value) return

  try {
    const res = await productsAPI.getById(route.query.id)
    Object.assign(form, res)
  } catch (error) {
    ElMessage.error(t('product.loadFailed'))
  }
}

const handleSubmit = async () => {
  if (!formRef.value) return

  await formRef.value.validate(async (valid) => {
    if (!valid) return

    loading.value = true
    try {
      if (isEdit.value) {
        await productsAPI.update(route.query.id, form)
        ElMessage.success(t('product.updateSuccess'))
      } else {
        await productsAPI.create(form)
        ElMessage.success(t('product.createSuccess'))
      }
      router.push('/products')
    } catch (error) {
      ElMessage.error(error.message || t('common.error'))
    } finally {
      loading.value = false
    }
  })
}

const handleBack = () => {
  router.back()
}

onMounted(() => {
  loadProduct()
})
</script>

<style scoped lang="scss">
.product-form {
  .page-header {
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 20px;

    h2 {
      margin: 0;
    }
  }

  .el-input-number {
    width: 200px;
  }
}
</style>
