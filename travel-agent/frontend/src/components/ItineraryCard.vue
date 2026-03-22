<script setup lang="ts">
import type { ItineraryCard as ItineraryCardType } from '@/types/plan'

defineProps<{
  items: ItineraryCardType[]
}>()
</script>

<template>
  <el-card class="glass-card" shadow="never">
    <template #header>
      <div class="section-header">
        <div>
          <h3>行程规划</h3>
          <p>按照天数拆解，并展示上午 / 下午 / 晚上建议。</p>
        </div>
      </div>
    </template>

    <el-timeline>
      <el-timeline-item
        v-for="item in items"
        :key="item.day_label"
        :timestamp="item.day_label"
        placement="top"
      >
        <el-card shadow="hover" class="day-card">
          <div class="day-card__head">
            <div>
              <strong>{{ item.theme }}</strong>
              <p>{{ item.area }} · {{ item.focus }} · {{ item.pace }}</p>
            </div>
            <el-tag effect="light">{{ item.area }}</el-tag>
          </div>

          <el-row :gutter="12">
            <el-col v-for="slot in item.slots" :key="slot.slot" :xs="24" :md="8">
              <div class="slot-card">
                <div class="slot-card__top">
                  <span>{{ slot.slot }}</span>
                  <el-tag size="small" :type="slot.indoor ? 'success' : 'info'" effect="light">
                    {{ slot.indoor ? '室内优先' : '常规' }}
                  </el-tag>
                </div>
                <h4>{{ slot.title }}</h4>
                <div class="slot-location">{{ slot.location }}</div>
                <p>{{ slot.reason }}</p>
              </div>
            </el-col>
          </el-row>

          <div v-if="item.route_hint" class="route-hint">
            交通提示：前往下一片区 {{ item.route_hint.to }}，约 {{ item.route_hint.duration_minutes }} 分钟，
            {{ item.route_hint.recommended_mode }}，距离 {{ item.route_hint.distance_km }} km
          </div>

          <el-alert
            v-if="item.notes.length"
            title="注意事项"
            type="warning"
            show-icon
            :closable="false"
          >
            <template #default>
              <ul>
                <li v-for="note in item.notes" :key="note">{{ note }}</li>
              </ul>
            </template>
          </el-alert>
        </el-card>
      </el-timeline-item>
    </el-timeline>
  </el-card>
</template>

<style scoped>
.section-header h3 {
  margin: 0;
  font-size: 24px;
}

.section-header p {
  margin: 6px 0 0;
  color: #60708a;
}

.day-card {
  border-radius: 20px;
}

.day-card__head {
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
  gap: 16px;
  margin-bottom: 14px;
}

.day-card__head p {
  margin: 6px 0 0;
  color: #64748b;
}

.slot-card {
  height: 100%;
  padding: 16px;
  border-radius: 16px;
  background: #f8fbff;
  border: 1px solid #e8f0fc;
}

.slot-card__top {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.slot-card h4 {
  margin: 12px 0 6px;
}

.slot-location {
  color: #3b82f6;
  margin-bottom: 8px;
}

.slot-card p {
  margin: 0;
  color: #516074;
  line-height: 1.7;
}

.route-hint {
  margin: 16px 0;
  padding: 12px 14px;
  border-radius: 14px;
  background: #eef8f1;
  color: #24623c;
}

ul {
  margin: 8px 0 0;
  padding-left: 18px;
}
</style>
