<script setup lang="ts">
defineProps<{
  raw: Record<string, unknown>
}>()
</script>

<template>
  <el-card class="glass-card" shadow="never">
    <template #header>
      <div class="section-header">
        <div>
          <h3>调试面板</h3>
          <p>默认折叠，可查看后端 presenter 原始输出。</p>
        </div>
      </div>
    </template>

    <el-collapse>
      <el-collapse-item title="查看原始 JSON" name="raw-json">
        <pre class="json-panel">{{ JSON.stringify(raw, null, 2) }}</pre>
      </el-collapse-item>
    </el-collapse>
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

.json-panel {
  margin: 0;
  padding: 16px;
  overflow: auto;
  border-radius: 16px;
  background: #101827;
  color: #d9e6ff;
  font-size: 12px;
  line-height: 1.7;
}
</style>
