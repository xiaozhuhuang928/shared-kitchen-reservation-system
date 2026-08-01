import request from './request'

/**
 * 获取预约页数据：GET /api/book?pid=&psid=
 * 返回 {placeList, dates, place, placeStadiumList, placeStadium, lists}
 */
export function getBook(pid, psid) {
  return request.get('/book', { params: { pid, psid } })
}

/**
 * 提交预约：POST /api/book/submit
 * data: {pid, psid, fare, itemIds:[], personCount, contact}
 */
export function submitBook(data) {
  return request.post('/book/submit', data)
}
