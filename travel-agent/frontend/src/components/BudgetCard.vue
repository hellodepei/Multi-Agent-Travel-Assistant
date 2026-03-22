<script setup lang="ts">
defineProps<{
  budget: {
    headline: { total: number; within_budget: boolean }
    breakdown: Array<{ label: string; value: number }>
    optimization_suggestions: string[]
  }
}>()
</script>

<template>
  <el-card class="glass-card" shadow="never">
    <template #header>
      <div class="section-header">
        <div>
          <h3>预算拆分</h3>
          <p>展示整体预算与主要成本构成。</p>
        </div>
        <el-tag :type="budget.headline.within_budget ? 'success' : 'danger'" effect="light">
          {{ budget.headline.within_budget ? '预算可控' : '预算超标' }}
        </el-tag>
      </div>
    </template>

    <div class="budget-headline">
      <span>预计总预算</span>
      <strong>{{ budget.headline.total }}</strong>
    </div>

    <el-descriptions :column="2" border>
      <el-descriptions-item
        v-for="item in budget.breakdown"
        :key="item.label"
        :label="item.label"
      >
        {{ item.value }}
      </el-descriptions-item>
    </el-descriptions>

    <el-alert
      v-if="budget.optimization_suggestions.length"
      title="预算优化建议"
      type="info"
      :closable="false"
      show-icon
      class="budget-alert"
    >
      <template #default>
        <ul>
          <li v-for="item in budget.optimization_suggestions" :key="item">{{ item }}</li>
        </ul>
      </template>
    </el-alert>
  </el-card>
</template>

<style scoped>
.section-header {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
}

.section-header h3 {
  margin: 0;
}

.section-header p {
  margin: 6px 0 0;
  color: #60708a;
}

.budget-headline {
  margin-bottom: 18px;
}

.budget-headline span {
  display: block;
  color: #6a778c;
  margin-bottom: 8px;
}

.budget-headline strong {
  font-size: 30px;
}

.budget-alert {
  margin-top: 16px;
}

ul {
  margin: 8px 0 0;
  padding-left: 18px;
}
</style>
