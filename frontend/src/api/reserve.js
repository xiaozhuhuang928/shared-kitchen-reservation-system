import request from './request'

/** 查看当前用户的预约记录：GET /api/reserve/list，返回 {reserveList, userReviews} */
export function getReserveList() {
  return request.get('/reserve/list')
}

/** 付款：POST /api/reserve/pay，传订单号 rid */
export function payReserve(rid) {
  return request.post('/reserve/pay', { rid })
}

/** 取消预约：POST /api/reserve/cancel，传订单号 rid */
export function cancelReserve(rid) {
  return request.post('/reserve/cancel', { rid })
}
