<template>
  <div class="skeleton-container" :style="{ padding: padding }">
    <template v-if="loading">
      <div v-for="i in count" :key="i" class="skeleton-item" :style="{ marginBottom: gap }">
        <div class="skeleton-line" :style="{ width: lineWidth, height: lineHeight }"></div>
      </div>
    </template>
    <slot v-else></slot>
  </div>
</template>

<script setup>
defineProps({
  loading: {
    type: Boolean,
    default: true
  },
  count: {
    type: Number,
    default: 3
  },
  padding: {
    type: String,
    default: '16px'
  },
  gap: {
    type: String,
    default: '12px'
  },
  lineWidth: {
    type: String,
    default: '100%'
  },
  lineHeight: {
    type: String,
    default: '20px'
  }
})
</script>

<style scoped>
.skeleton-container {
  width: 100%;
}

.skeleton-item {
  width: 100%;
}

.skeleton-line {
  background: linear-gradient(90deg, #f0f0f0 25%, #e0e0e0 50%, #f0f0f0 75%);
  background-size: 200% 100%;
  animation: skeleton-loading 1.5s infinite;
  border-radius: 4px;
}

@keyframes skeleton-loading {
  0% {
    background-position: 200% 0;
  }
  100% {
    background-position: -200% 0;
  }
}
</style>
