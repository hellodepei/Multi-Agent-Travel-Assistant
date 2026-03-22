<script setup lang="ts">
import type { PresentedPlan } from '@/types/plan'

defineProps<{
  plan: PresentedPlan
}>()
</script>

<template>
  <el-card class="glass-card" shadow="never">
    <div class="summary-head">
      <div>
        <div class="summary-kicker">Multi-Agent Travel Assistant</div>
        <h2>{{ plan.summary.title }}</h2>
        <p>{{ plan.summary.request }}</p>
      </div>
      <el-tag size="large" effect="light">{{ plan.summary.selected_skill }}</el-tag>
    </div>

    <el-row :gutter="16" class="summary-grid">
      <el-col :xs="24" :md="8">
        <div class="stat-card">
          <span>目的地</span>
          <strong>{{ plan.summary.destination || '-' }}</strong>
        </div>
      </el-col>
      <el-col :xs="24" :md="8">
        <div class="stat-card">
          <span>行程天数</span>
          <strong>{{ plan.summary.duration_days }} 天</strong>
        </div>
      </el-col>
      <el-col :xs="24" :md="8">
        <div class="stat-card">
          <span>预算目标</span>
          <strong>{{ plan.summary.budget || '-' }} {{ plan.profile.budget_currency }}</strong>
        </div>
      </el-col>
    </el-row>

    <div class="knowledge-box">
      <div class="knowledge-row">
        <span class="label">画像偏好</span>
        <div class="chips">
          <el-tag v-for="item in plan.profile.preferences" :key="item" effect="light">{{ item }}</el-tag>
        </div>
      </div>
      <div class="knowledge-row">
        <span class="label">关键亮点</span>
        <ul>
          <li v-for="item in plan.knowledge_panel.highlights" :key="item">{{ item }}</li>
        </ul>
      </div>
      <div class="knowledge-row">
        <span class="label">知识增强</span>
        <div class="chips">
          <el-tag :type="plan.summary.knowledge_gap.has_gap ? 'warning' : 'success'" effect="light">
            {{ plan.summary.knowledge_gap.has_gap ? '检测到知识缺口' : '本地知识充足' }}
          </el-tag>
          <el-tag v-if="plan.summary.knowledge_enrichment.cache_hit" type="info" effect="light">命中缓存</el-tag>
          <el-tag v-if="plan.summary.knowledge_enrichment.used_external_enrichment" type="success" effect="light">已外部补全</el-tag>
        </div>
      </div>
    </div>
  </el-card>
</template>

<style scoped>
.summary-head {
  display: flex;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 18px;
}

.summary-kicker {
  color: #3b82f6;
  font-size: 13px;
  text-transform: uppercase;
  letter-spacing: 0.08em;
}

h2 {
  margin: 6px 0 10px;
  font-size: 28px;
}

p {
  margin: 0;
  color: #5f6d84;
  line-height: 1.7;
}

.summary-grid {
  margin-bottom: 18px;
}

.stat-card {
  padding: 18px;
  border-radius: 18px;
  background: linear-gradient(180deg, #f7faff 0%, #eff5ff 100%);
}

.stat-card span {
  display: block;
  font-size: 13px;
  color: #6d7b90;
  margin-bottom: 8px;
}

.stat-card strong {
  font-size: 22px;
}

.knowledge-box {
  display: grid;
  gap: 14px;
}

.knowledge-row .label {
  display: inline-block;
  margin-bottom: 8px;
  font-weight: 600;
}

.chips {
  display: flex;
  gap: 8px;
  flex-wrap: wrap;
}

ul {
  margin: 0;
  padding-left: 18px;
  color: #435066;
  line-height: 1.7;
}
</style>
