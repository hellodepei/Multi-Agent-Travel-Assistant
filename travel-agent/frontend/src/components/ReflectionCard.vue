<script setup lang="ts">
defineProps<{
  reflection: {
    approved: boolean
    risks: string[]
    strengths: string[]
    optimization_suggestions: string[]
    revised_items: string[]
  }
}>()
</script>

<template>
  <el-card class="glass-card" shadow="never">
    <template #header>
      <div class="section-header">
        <div>
          <h3>Reflection 审查</h3>
          <p>展示风险提醒、优化建议与自动修正结果。</p>
        </div>
        <el-tag :type="reflection.approved ? 'success' : 'warning'" effect="light">
          {{ reflection.approved ? '已通过审查' : '需要人工关注' }}
        </el-tag>
      </div>
    </template>

    <div class="reflection-grid">
      <div class="reflection-column">
        <h4>风险提醒</h4>
        <el-empty v-if="!reflection.risks.length" description="未发现明显风险" />
        <ul v-else>
          <li v-for="item in reflection.risks" :key="item">{{ item }}</li>
        </ul>
      </div>

      <div class="reflection-column">
        <h4>优化建议</h4>
        <el-empty v-if="!reflection.optimization_suggestions.length" description="暂无额外建议" />
        <ul v-else>
          <li v-for="item in reflection.optimization_suggestions" :key="item">{{ item }}</li>
        </ul>
      </div>
    </div>

    <el-alert
      v-if="reflection.revised_items.length"
      title="已修正项"
      type="success"
      :closable="false"
      show-icon
    >
      <template #default>
        <ul>
          <li v-for="item in reflection.revised_items" :key="item">{{ item }}</li>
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

.reflection-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 16px;
}

.reflection-column {
  padding: 16px;
  border-radius: 18px;
  background: #f8fbff;
}

.reflection-column h4 {
  margin-top: 0;
}

ul {
  margin: 0;
  padding-left: 18px;
  color: #4b596f;
  line-height: 1.7;
}

@media (max-width: 768px) {
  .reflection-grid {
    grid-template-columns: 1fr;
  }
}
</style>
