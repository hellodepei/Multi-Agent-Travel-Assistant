<script setup lang="ts">
defineProps<{
  insights: {
    weather: Array<Record<string, any>>
    routes: Array<Record<string, any>>
    pois: Array<Record<string, any>>
    currency: Record<string, any>
    hotel_area: Record<string, any>
  }
}>()
</script>

<template>
  <el-card class="glass-card" shadow="never">
    <template #header>
      <div class="section-header">
        <div>
          <h3>工具结果摘要</h3>
          <p>汇总天气、路线、POI、汇率与住宿区域建议。</p>
        </div>
      </div>
    </template>

    <el-row :gutter="16">
      <el-col :xs="24" :md="8">
        <div class="mini-card">
          <h4>天气</h4>
          <template v-for="item in insights.weather" :key="`${item.location}-${item.summary}`">
            <div class="mini-line">{{ item.location }} · {{ item.summary }}</div>
            <div class="mini-muted">{{ item.temperature_range }} · 户外适合：{{ item.outdoor_ok ? '是' : '否' }}</div>
          </template>
        </div>
      </el-col>

      <el-col :xs="24" :md="8">
        <div class="mini-card">
          <h4>汇率</h4>
          <div class="mini-line">{{ insights.currency.from_currency }} → {{ insights.currency.to_currency }}</div>
          <div class="mini-muted">汇率：{{ insights.currency.exchange_rate }}</div>
          <div class="mini-muted">换算结果：{{ insights.currency.converted_amount }}</div>
        </div>
      </el-col>

      <el-col :xs="24" :md="8">
        <div class="mini-card">
          <h4>住宿区域建议</h4>
          <div class="mini-line">{{ insights.hotel_area.recommendation || '-' }}</div>
          <div class="mini-muted">{{ insights.hotel_area.rationale }}</div>
        </div>
      </el-col>
    </el-row>

    <el-row :gutter="16" class="tool-grid">
      <el-col :xs="24" :md="12">
        <div class="mini-card">
          <h4>路线摘要</h4>
          <ul>
            <li v-for="item in insights.routes" :key="`${item.origin}-${item.destination}`">
              {{ item.origin }} → {{ item.destination }} · {{ item.duration_minutes }} 分钟 · {{ item.recommended_mode }}
            </li>
          </ul>
        </div>
      </el-col>

      <el-col :xs="24" :md="12">
        <div class="mini-card">
          <h4>POI 推荐</h4>
          <ul>
            <li v-for="item in insights.pois" :key="item.category">
              {{ item.category }}：{{ item.items?.join(' / ') || '-' }}
            </li>
          </ul>
        </div>
      </el-col>
    </el-row>
  </el-card>
</template>

<style scoped>
.section-header h3 {
  margin: 0;
}

.section-header p {
  margin: 6px 0 0;
  color: #60708a;
}

.mini-card {
  height: 100%;
  padding: 16px;
  border-radius: 18px;
  background: #f8fbff;
  border: 1px solid #ecf2fb;
}

.mini-card h4 {
  margin-top: 0;
}

.mini-line {
  font-weight: 600;
  margin-bottom: 6px;
}

.mini-muted {
  color: #5d6c84;
  line-height: 1.6;
}

.tool-grid {
  margin-top: 16px;
}

ul {
  margin: 0;
  padding-left: 18px;
  color: #4b596f;
  line-height: 1.7;
}
</style>
