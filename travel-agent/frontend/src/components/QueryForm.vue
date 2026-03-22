<script setup lang="ts">
import { ref, watch } from 'vue'

const props = defineProps<{
  loading: boolean
}>()

const emit = defineEmits<{
  submit: [value: string]
  clear: []
}>()

const defaultPrompt = '我想 6 月去东京玩 5 天，预算 8000，喜欢动漫和美食，不想太赶，帮我做一个计划'
const query = ref(defaultPrompt)

watch(
  () => props.loading,
  (value) => {
    if (!value && !query.value.trim()) {
      query.value = defaultPrompt
    }
  },
)

function handleSubmit() {
  emit('submit', query.value)
}

function handleClear() {
  query.value = ''
  emit('clear')
}
</script>

<template>
  <el-card class="glass-card query-card" shadow="never">
    <div class="query-card__header">
      <div>
        <h2>输入旅行需求</h2>
        <p>支持自然语言输入，例如目的地、天数、预算、兴趣偏好、雨天改线等。</p>
      </div>
      <el-tag type="success" effect="light">Plan + RAG + Tools + Reflection</el-tag>
    </div>

    <el-input
      v-model="query"
      type="textarea"
      :rows="6"
      resize="none"
      placeholder="例如：帮我做一个 7 天日本亲子游行程，预算控制在 15000 以内"
    />

    <div class="query-card__tips">
      <el-text type="info">示例：如果下雨，帮我把第三天改成室内行程。</el-text>
    </div>

    <div class="query-card__actions">
      <el-button type="primary" size="large" :loading="loading" @click="handleSubmit">
        开始规划
      </el-button>
      <el-button size="large" @click="handleClear">清空</el-button>
    </div>
  </el-card>
</template>

<style scoped>
.query-card {
  padding: 8px;
}

.query-card__header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
  margin-bottom: 18px;
}

.query-card__header h2 {
  margin: 0 0 6px;
  font-size: 22px;
}

.query-card__header p {
  margin: 0;
  color: #60708a;
  line-height: 1.6;
}

.query-card__tips {
  margin-top: 12px;
}

.query-card__actions {
  display: flex;
  gap: 12px;
  margin-top: 18px;
}
</style>
