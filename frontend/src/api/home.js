import request from './request'

/** 首页数据：GET /api/home，返回 {places:厨房列表, news:公告列表} */
export function getHome() {
  return request.get('/home')
}

/** 所有厨房列表：GET /api/places，厨房介绍页用 */
export function getPlaces() {
  return request.get('/places')
}
