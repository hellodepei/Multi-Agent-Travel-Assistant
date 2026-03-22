<script setup lang="ts">
import { computed, onMounted } from 'vue'
import { ElMessage } from 'element-plus'

import BudgetCard from '@/components/BudgetCard.vue'
import ItineraryCard from '@/components/ItineraryCard.vue'
import PlanSummaryCard from '@/components/PlanSummaryCard.vue'
import QueryForm from '@/components/QueryForm.vue'
import RawJsonPanel from '@/components/RawJsonPanel.vue'
import ReflectionCard from '@/components/ReflectionCard.vue'
import ToolInsightsCard from '@/components/ToolInsightsCard.vue'
import { usePlannerStore } from '@/stores/planner'

const store = usePlannerStore()

const loadingText = computed(() => {
  if (!store.loading) return ''
  return '正在解析需求、检索知识、调用工具并生成旅行方案...'
})

async function handleSubmit(query: string) {
  if (!query.trim()) {
    ElMessage.warning('请输入旅行需求后再开始规划')
    return
  }

  await store.generate(query)
  if (store.error) {
    ElMessage.error(store.error)
  }
}

function handleClear() {
  store.clear()
}

onMounted(() => {
  store.checkHealth()
})
</script>

<template>
  <div class="page-shell">
    <header class="planner-header">
      <div class="planner-header__copy">
        <div class="planner-header__eyebrow">AI Travel Planning Demo</div>
        <h1>Multi-Agent Travel Assistant</h1>
        <p>
          基于多智能体编排、RAG、本地知识增强、工具调用与 Reflection 的旅行规划系统。
          当前前端通过 FastAPI 调用后端，展示结构化旅行方案。
        </p>
      </div>
      <div class="planner-header__status glass-card">
        <div class="status-label">后端状态</div>
        <strong>{{ store.apiHealthy ? 'Connected' : 'Unavailable' }}</strong>
        <span>{{ store.apiHealthy ? 'API 已连接，可正常规划' : 'API 异常，检查服务是否启动' }}</span>
      </div>
    </header>

    <QueryForm :loading="store.loading" @submit="handleSubmit" @clear="handleClear" />

    <el-alert
      v-if="store.error"
      class="section-gap"
      type="error"
      :title="store.error"
      show-icon
      :closable="false"
    />

    <el-alert
      v-if="store.loading"
      class="section-gap"
      type="info"
      :title="loadingText"
      show-icon
      :closable="false"
    />

    <el-alert
      v-for="warning in store.warnings"
      :key="warning"
      class="section-gap"
      type="warning"
      :title="warning"
      :closable="false"
      show-icon
    />

    <template v-if="store.plan">
      <div class="section-gap">
        <PlanSummaryCard :plan="store.plan" />
      </div>

      <div class="content-grid section-gap">
        <div class="content-main">
          <ItineraryCard :items="store.plan.itinerary_cards" />
        </div>
        <div class="content-side">
          <BudgetCard :budget="store.plan.budget_cards" />
          <ReflectionCard :reflection="store.plan.reflection_items" />
        </div>
      </div>

      <div class="section-gap">
        <ToolInsightsCard :insights="store.plan.tool_insights" />
      </div>

      <div class="section-gap">
        <RawJsonPanel :raw="store.plan.raw_json" />
      </div>
    </template>
  </div>
</template>

<style scoped>
.planner-header {
  display: grid;
  grid-template-columns: minmax(0, 1fr) 280px;
  gap: 20px;
  margin-bottom: 24px;
}

.planner-header__eyebrow {
  color: #2563eb;
  text-transform: uppercase;
  letter-spacing: 0.08em;
  font-size: 13px;
  margin-bottom: 10px;
}

.planner-header__copy h1 {
  margin: 0 0 10px;
  font-size: 42px;
}

.planner-header__copy p {
  max-width: 760px;
  margin: 0;
  color: #5c6d83;
  font-size: 16px;
  line-height: 1.8;
}

.planner-header__status {
  padding: 22px;
  display: flex;
  flex-direction: column;
  justify-content: center;
}

.planner-header__status strong {
  margin: 8px 0;
  font-size: 28px;
}

.planner-header__status span,
.status-label {
  color: #63738a;
}

.section-gap {
  margin-top: 20px;
}

.content-grid {
  display: grid;
  grid-template-columns: minmax(0, 1.8fr) minmax(320px, 0.9fr);
  gap: 20px;
}

.content-side {
  display: grid;
  gap: 20px;
  align-content: start;
}

@media (max-width: 1100px) {
  .planner-header,
  .content-grid {
    grid-template-columns: 1fr;
  }
}
</style>
