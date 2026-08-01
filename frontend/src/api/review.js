import request from './request'

/**
 * 提交评价：POST /api/review/add
 * data: {rid, score, content}
 */
export function addReview(data) {
  return request.post('/review/add', data)
}

/** 查看某厨房的评价：GET /api/review/list?pid=，返回 {reviews, avgScore, count} */
export function getReviewList(pid) {
  return request.get('/review/list', { params: { pid } })
}
