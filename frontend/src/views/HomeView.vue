<script setup>
import { ref, onMounted } from 'vue'
import { useRouter } from 'vue-router'
import { getHome } from '@/api/home'

// 小白讲解：首页。进来时调 /api/home 拿数据：
// - places：前 5 个厨房，显示成列表
// - news：前 5 条公告，显示成列表
// 顶部用 el-carousel 做轮播图（复用旧版的 2/3/4.jpg）。
const router = useRouter()
const places = ref([])
const news = ref([])
// 轮播图用的三张图（放在 public/image/fore/ 下）
const banners = ['/image/fore/2.jpg', '/image/fore/3.jpg', '/image/fore/4.jpg']

onMounted(async () => {
  const res = await getHome()
  places.value = res.data.places || []
  news.value = res.data.news || []
})

// 公告时间格式化：后端返回的 time 可能是字符串数组或 ISO 字符串，统一转成可读字符串
function formatTime(t) {
  if (!t) return ''
  // 如果是数组（Spring Boot 默认序列化 LocalDateTime 为 [y,m,d,h,m,s]）
  if (Array.isArray(t)) {
    return t.slice(0, 3).join('-') + ' ' + t.slice(3, 6).join(':')
  }
  return String(t).replace('T', ' ').substring(0, 19)
}
</script>

<template>
  <!-- 轮播图 -->
  <el-carousel height="380px" :interval="4000" class="carousel">
    <el-carousel-item v-for="(img, i) in banners" :key="i">
      <img :src="img" class="carousel-img" />
    </el-carousel-item>
  </el-carousel>

  <el-row :gutter="20" style="margin-top: 20px">
    <!-- 左侧：厨房列表 -->
    <el-col :span="12">
      <el-card>
        <template #header>
          <span style="font-weight: bold">厨房列表</span>
        </template>
        <div v-for="p in places" :key="p.id" class="list-item" @click="router.push('/introduce')">
          <span style="color: #00aaee">>> &nbsp;</span>{{ p.name }}
        </div>
        <el-empty v-if="!places.length" description="暂无厨房" />
      </el-card>
    </el-col>

    <!-- 右侧：公告列表 -->
    <el-col :span="12">
      <el-card>
        <template #header>
          <span style="font-weight: bold">最新公告</span>
        </template>
        <div v-for="n in news" :key="n.id" class="list-item news-item">
          <span class="news-title">{{ n.title }}</span>
          <span class="news-time">{{ formatTime(n.time) }}</span>
        </div>
        <el-empty v-if="!news.length" description="暂无公告" />
      </el-card>
    </el-col>
  </el-row>
</template>

<style scoped>
.carousel-img {
  width: 100%;
  height: 100%;
  object-fit: cover;
}
.list-item {
  height: 36px;
  line-height: 36px;
  border-bottom: 1px dashed #ced8df;
  cursor: pointer;
  color: #666;
}
.list-item:hover {
  color: #409eff;
}
.news-item {
  display: flex;
  justify-content: space-between;
}
.news-time {
  color: #999;
  font-size: 13px;
}
</style>
