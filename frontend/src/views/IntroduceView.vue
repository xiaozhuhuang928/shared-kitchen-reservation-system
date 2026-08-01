<script setup>
import { ref, computed, onMounted } from 'vue'
import { getPlaces } from '@/api/home'

// 小白讲解：厨房介绍页。
// 左边是所有厨房的名字列表，点一个右边就显示这个厨房的详情。
// 进来时调 /api/places 拿所有厨房，默认选中第一个。
const placeList = ref([])
const currentId = ref(null)

// 当前选中的厨房对象（用计算属性从列表里找）
const current = computed(() => placeList.value.find(p => p.id === currentId.value))

onMounted(async () => {
  const res = await getPlaces()
  placeList.value = res.data || []
  if (placeList.value.length > 0) {
    currentId.value = placeList.value[0].id
  }
})

function selectPlace(id) {
  currentId.value = id
}
</script>

<template>
  <el-row :gutter="20">
    <!-- 左侧：厨房列表 -->
    <el-col :span="6">
      <el-card>
        <template #header>
          <span style="font-weight: bold">厨房列表</span>
        </template>
        <div
          v-for="p in placeList"
          :key="p.id"
          class="place-menu-item"
          :class="{ active: p.id === currentId }"
          @click="selectPlace(p.id)"
        >
          {{ p.name }}
        </div>
      </el-card>
    </el-col>

    <!-- 右侧：厨房详情 -->
    <el-col :span="18">
      <el-card v-if="current">
        <h2>{{ current.name }}</h2>
        <img
          :src="`/image/place/${current.id}.jpg`"
          :alt="current.name"
          class="place-img"
          @error="(e) => e.target.style.display = 'none'"
        />
        <p><b>位置：</b>{{ current.location }}</p>
        <p><b>简介：</b>{{ current.introduction }}</p>
      </el-card>
      <el-empty v-else description="暂无厨房信息" />
    </el-col>
  </el-row>
</template>

<style scoped>
.place-menu-item {
  padding: 10px 15px;
  cursor: pointer;
  border-bottom: 1px solid #eee;
}
.place-menu-item:hover {
  background-color: #f0f7ff;
}
.place-menu-item.active {
  background-color: #409eff;
  color: #fff;
}
.place-img {
  max-width: 100%;
  max-height: 300px;
  margin: 10px 0;
}
</style>
