package project.servlet;

import org.springframework.web.util.HtmlUtils;
import project.bean.*;
import project.dao.*;
import project.util.Page;

import javax.servlet.ServletException;
import javax.servlet.annotation.WebServlet;
import javax.servlet.http.HttpServlet;
import javax.servlet.http.HttpServletRequest;
import javax.servlet.http.HttpServletResponse;
import java.io.IOException;
import java.util.*;

@WebServlet(name = "ForeServlet")
public class ForeServlet extends  BaseForeServlet{
    //主页
    public String home(HttpServletRequest request, HttpServletResponse response, Page page) {
        //厨房
        List<Place> placeList = placeDAO.list(0, 5);
        request.setAttribute("places", placeList);
        //通知
        List<News> newsList = newsDAO.list(0, 5);
        request.setAttribute("news", newsList);
        request.setAttribute("where", "home.jsp");
        return "home.jsp";
    }
    //厨房介绍页
    public String introduce(HttpServletRequest request, HttpServletResponse response, Page page) {
        request.setAttribute("where", "introduce.jsp");

        List<Place> placeList = placeDAO.list();
        request.setAttribute("placeList", placeList);

        return "introduce.jsp";
    }

    //注册
    public String register(HttpServletRequest request, HttpServletResponse response, Page page) {
        // 先取原始参数做空值校验，避免下方转码时 name 为 null 抛 NullPointerException 导致 500
        String rawName = request.getParameter("name");
        String password = request.getParameter("password");
        String email = request.getParameter("email");
        if (rawName == null || rawName.trim().isEmpty() || password == null || password.isEmpty()) {
            request.setAttribute("msg", "*用户名和密码不能为空");
            return "register.jsp";
        }
        try {
            // 统一用 decodeName 处理用户名：还原 UTF-8 中文 + HTML 转义防 XSS
            String name = decodeName(rawName, request);
            boolean exist = userDAO.isExist(name);

            if (exist) {
                request.setAttribute("msg", "*用户名已经被使用！");
                return "register.jsp";
            }
            User user = new User();
            user.setName(name);
            user.setPassword(password);
            user.setEmail(email);
            userDAO.add(user);
        } catch (IOException e) {
            e.printStackTrace();
        }
        // 需求变更：注册仅完成账号创建，不自动登录。
        // 原来这里调 login(request, response, page) 会把 user 塞进 session 直接登录，
        // 现在改成跳到登录页，让用户手动输入账号密码登录，更符合安全规范。
        request.setAttribute("msg", "注册成功，请登录");
        return "login.jsp";
    }

    /**
     * Bug H 修复：统一处理用户名。
     * 当 EncodingFilter 正确放在最前面、并调用了 request.setCharacterEncoding("UTF-8") 时，
     * Tomcat 会按 UTF-8 解码参数，这时候再做一次 "ISO-8859-1 → UTF-8" 会把中文变成 ???? 或乱码。
     * 所以要按 encoding 是否为 UTF-8 有条件地转码。最后统一做 HTML 转义防 XSS。
     * rawName 为 null 时返回 null，由调用方决定（避免 NPE）。
     */
    private String decodeName(String rawName, HttpServletRequest request) throws IOException {
        if (rawName == null) {
            return null;
        }
        String enc = request.getCharacterEncoding();
        String name;
        if (enc == null || !"UTF-8".equalsIgnoreCase(enc.trim())) {
            // Filter 没起作用（比如旧部署），Tomcat 仍用 ISO-8859-1
            name = new String(rawName.getBytes("ISO-8859-1"), "UTF-8");
        } else {
            // Filter 按 UTF-8 正确解码，直接用原值
            name = rawName;
        }
        return HtmlUtils.htmlEscape(name);
    }

    /** 老版本兼容：没传 request 时按 ISO→UTF-8（与以前行为一致，避免影响别处） */
    private String decodeName(String rawName) throws IOException {
        return decodeName(rawName, null);
    }


    //登陆、登出
    public String login(HttpServletRequest request, HttpServletResponse response, Page page) {
        try {
            // 统一用 decodeName 处理用户名，与 register / loginAjax 保持一致
            String name = decodeName(request.getParameter("name"), request);
            String password = request.getParameter("password");

            User user = userDAO.get(name, password);

            if (user == null) {
                request.setAttribute("msg", "账号密码错误");
                return "login.jsp";
            } else if (user.getName().equals("root")) {
                return "@admin_place_list";
            }
            request.getSession().setAttribute("user", user);

        } catch (IOException e) {
            e.printStackTrace();
        }
        return "@forehome";
    }

    public String logout(HttpServletRequest request, HttpServletResponse response, Page page) {
        request.getSession().removeAttribute("user");
        return "@forehome";
    }

    public String checkLogin(HttpServletRequest request, HttpServletResponse response, Page page) {
        User user =(User) request.getSession().getAttribute("user");
        if(null!=user)
            return "%success";
        return "%fail";
    }

    public String loginAjax(HttpServletRequest request, HttpServletResponse response, Page page) {
        String password = request.getParameter("password");
        try {
            // 修复：与 login 保持一致，对用户名做转码 + HTML 转义，
            // 否则含特殊字符/中文的用户名登录结果会与 login 不一致
            String name = decodeName(request.getParameter("name"), request);
            User user = userDAO.get(name,password);

            if(null==user){
                return "%fail";
            }
            request.getSession().setAttribute("user", user);
            return "%success";
        } catch (IOException e) {
            e.printStackTrace();
            return "%fail";
        }
    }


    //预定页
    public String book(HttpServletRequest request, HttpServletResponse response, Page page) {

        //所有厨房
        List<Place> placeList = new PlaceDAO().list();
        request.setAttribute("placeList", placeList);

        //可选日期信息
        Date current = new Date(System.currentTimeMillis());
        Calendar calendar = Calendar.getInstance();
        calendar.setTime(current);
        List<java.sql.Date> dateValid = new ArrayList<>();
        calendar.add(Calendar.DATE, 0);
        dateValid.add(new java.sql.Date(calendar.getTimeInMillis()));
        calendar.add(Calendar.DATE, 1);
        dateValid.add(new java.sql.Date(calendar.getTimeInMillis()));
        calendar.add(Calendar.DATE, 1);
        dateValid.add(new java.sql.Date(calendar.getTimeInMillis()));
        request.setAttribute("dates", dateValid);

        //当前所选厨房、厨房、安排表
        String pid = request.getParameter("pid");
        String psid = request.getParameter("psid");


        Place place = null;     //厨房：需要填充厨房
        PlaceStadium placeStadium = null;       //厨房：需要填充安排表
        String date = null;   //日期：切换厨房或厨房设的日期

        //获得厨房
        if (pid == null) {  //未选择厨房
            place = placeList.get(0);
        } else {
            place = placeDAO.get(Integer.parseInt(pid));
        }
        placeStadiumDAO.fill(place);  //填充厨房的厨房
        request.setAttribute("place", place);

        //获得厨房
        if (psid == null) {   //未选择厨房
            if(place!=null && place.getPlaceStadium().size()>0){
                placeStadium = place.getPlaceStadium().get(0);
            }
        } else {    //选过厨房，移除默认厨房
            placeStadium = placeStadiumDAO.get(Integer.parseInt(psid));
            placeStadiumDAO.fill(placeStadium.getPlace());
            request.removeAttribute("place");
            request.setAttribute("place", placeStadium.getPlace());
        }
        request.setAttribute("placeStadium", placeStadium);
        if(placeStadium != null){
            request.setAttribute("name", placeStadium.getName());
        }
        List<List<StadiumPlan>> lists = new ArrayList<>();
        //每个日期获得一个安排表列表
        for (int i = 0; i < dateValid.size(); i++){
            lists.add(stadiumPlanDAO.search(placeStadium.getId(), dateValid.get(i)));
        }

        request.setAttribute("lists", lists);


        if (date == null) {
            date = dateValid.get(0).toString();
        }
        request.setAttribute("date", date);
        request.setAttribute("where", "book.jsp");

        if (request.getParameter("flag") != null)
            request.setAttribute("flag", 1);

        return "book.jsp";
    }
    //订单生成：安排项修改为：未付款，订单修改为未付款
    public String bookSubmit(HttpServletRequest request, HttpServletResponse response, Page page) {
        /* 1. 登录态校验：未登录先跳登录页 */
        User user = (User) request.getSession().getAttribute("user");
        if (user == null) {
            return "@forelogin";
        }
        /* 2. 参数非空校验 + 数字校验，避免 NumberFormatException 导致 500 */
        String pidStr = request.getParameter("pid");
        String psidStr = request.getParameter("psid");
        String fareStr = request.getParameter("fare");
        if (pidStr == null || psidStr == null || fareStr == null
                || pidStr.isEmpty() || psidStr.isEmpty() || fareStr.isEmpty()) {
            request.setAttribute("flag", 2); // flag=2 代表参数缺失
            return "@forebook?flag=2";
        }
        int pid, psid, fare;
        try {
            pid = Integer.parseInt(pidStr);
            psid = Integer.parseInt(psidStr);
            fare = Integer.parseInt(fareStr);
        } catch (NumberFormatException e) {
            return "@forebook?flag=2";
        }
        if (fare < 0) {
            return "@forebook?flag=2";
        }
        /* 2.1 预约人数和联系方式校验（需求书要求填写） */
        String personCountStr = request.getParameter("personCount");
        String contact = request.getParameter("contact");
        if (personCountStr == null || personCountStr.isEmpty()
                || contact == null || contact.trim().isEmpty()) {
            return "@forebook?flag=2";
        }
        int personCount;
        try {
            personCount = Integer.parseInt(personCountStr);
        } catch (NumberFormatException e) {
            return "@forebook?flag=2";
        }
        if (personCount < 1 || personCount > 20) {
            return "@forebook?flag=2";
        }
        contact = contact.trim();
        if (contact.length() < 6 || contact.length() > 20) {
            return "@forebook?flag=2";
        }
        /* 3. 收集预约时段 id（除了 pid/psid/fare 以外的参数名都是时段 id） */
        List<Integer> itemIds = new ArrayList<>();
        Enumeration<String> all = request.getParameterNames();
        while (all.hasMoreElements()) {
            String k = all.nextElement();
            if ("pid".equals(k) || "psid".equals(k) || "fare".equals(k)
                    || "personCount".equals(k) || "contact".equals(k)) continue;
            try {
                int itemId = Integer.parseInt(k);
                itemIds.add(itemId);
            } catch (NumberFormatException ignored) {
                // 忽略非法参数名
            }
        }
        /* 4. 时段数量校验：0 个时段直接拒绝（前端有限制，后端也要拦） */
        if (itemIds.isEmpty()) {
            return "@forebook?flag=2";
        }
        /* 5. 重复占用校验：每个时段状态必须是"空闲"才允许预约，
              否则说明两个人抢同一个时段或用户重复提交，要拦下来。 */
        List<StadiumPlanItem> realItems = new ArrayList<>();
        int realFare = 0;
        PlaceStadium placeStadium = placeStadiumDAO.get(psid);
        int unitFare = (placeStadium != null) ? placeStadium.getFare() : 0;
        for (Integer id : itemIds) {
            StadiumPlanItem item = stadiumPlanItemDAO.get(id);
            if (item == null) continue;          // 不存在的时段直接跳过
            if (!"空闲".equals(item.getStatus())) {
                // 非空闲（已被预约/维护）= 预约失败，带错误提示 flag=3
                return "@forebook?flag=3";
            }
            realItems.add(item);
            realFare += unitFare;
        }
        if (realItems.isEmpty()) {
            return "@forebook?flag=2";
        }
        // 用真实计算的 fare 覆盖前端传入（避免前端改 fare 改少）
        if (realFare < fare) fare = realFare;

        /* 6. 新增订单 */
        Reserve reserve = new Reserve();
        reserve.setTime(new java.sql.Timestamp(System.currentTimeMillis()));
        Place place = placeDAO.get(pid);
        String placeName = (place != null) ? place.getName() : "";
        String psName = (placeStadium != null) ? placeStadium.getName() : "";
        reserve.setName(placeName + psName);
        reserve.setFare(realFare);
        reserve.setStatus("未付款");
        reserve.setUser(user);
        reserve.setPersonCount(personCount);
        reserve.setContact(contact);
        reserveDAO.add(reserve);

        /* 7. 逐个时段把状态改成"未付款"+ 新增订单项 */
        for (StadiumPlanItem item : realItems) {
            stadiumPlanItemDAO.edit(item.getId(), "未付款");
            ReserveItem reserveItem = new ReserveItem();
            reserveItem.setStadiumPlanItem(item);
            reserveItem.setReserveId(reserve.getId());
            reserveItemDAO.add(reserveItem);
        }

        return "@forebook?flag=1";
    }

    //用户页及操作
    public String user(HttpServletRequest request, HttpServletResponse response, Page page) {
        // 必须先登录，不然 user.getId() 会 NPE，所以先做登录态校验
        User user = (User) request.getSession().getAttribute("user");
        if (user == null) {
            return "@forelogin";
        }
        List<Reserve> reserveList = reserveDAO.list(user.getId());
        for (int i = 0; i < reserveList.size(); i++) {
            reserveItemDAO.fill(reserveList.get(i));
        }
        request.setAttribute("reserveList", reserveList);
        // 把当前用户自己写过的评价也塞过去，方便 JSP 判断一个订单能不能评价
        request.setAttribute("userReviewList", reviewDAO.listByUid(user.getId()));
        return "user.jsp";
    }

    public String useredit(HttpServletRequest request, HttpServletResponse response, Page page) {
        User user = (User) request.getSession().getAttribute("user");
        if (user == null) {
            return "@forelogin";
        }
        String email = request.getParameter("email");
        // 基本邮箱格式校验（必须含 @ 和 .），不能空
        if (email == null || email.isEmpty() || !email.contains("@") || !email.contains(".")) {
            request.setAttribute("emailError", "邮箱格式不正确");
            return user(request, response, page);
        }
        user.setEmail(email);
        userDAO.update(user);
        // session 里的 user 同步更新，免得下一次再取出来是旧邮箱
        request.getSession().setAttribute("user", userDAO.get(user.getId()));
        return user(request, response, page);
    }
    //付款及修改状态
    public String userPay(HttpServletRequest request, HttpServletResponse response, Page page) {
        User user = (User) request.getSession().getAttribute("user");
        if (user == null) {
            return "@forelogin";
        }
        String ridStr = request.getParameter("rid");
        if (ridStr == null || ridStr.isEmpty()) {
            return "@foreuser";
        }
        int rid;
        try {
            rid = Integer.parseInt(ridStr);
        } catch (NumberFormatException e) {
            return "@foreuser";
        }
        // 订单归属校验：只能付自己名下的订单，防止改 URL 付别人的
        java.util.List<Reserve> mine = reserveDAO.list(user.getId(), 0, Short.MAX_VALUE);
        boolean mineFlag = false;
        String status = null;
        for (Reserve r : mine) {
            if (r.getId() == rid) {
                mineFlag = true;
                status = r.getStatus();
                break;
            }
        }
        if (!mineFlag) {
            return "@foreuser";
        }
        // 只有"未付款"状态的订单才能点支付
        if (!"未付款".equals(status)) {
            return "@foreuser";
        }
        Reserve reserve = new Reserve();
        reserve.setId(rid);
        reserveDAO.edit(rid, "审核中");
        reserveItemDAO.fill(reserve);
        for (int i = 0; i < reserve.getReserveItemList().size(); i++) {
            stadiumPlanItemDAO.edit(reserve.getReserveItemList().get(i).getId(), "审核中");
        }
        return "@foreuser";
    }

    public String deleteReserve(HttpServletRequest request, HttpServletResponse response, Page page) {
        User user = (User) request.getSession().getAttribute("user");
        if (user == null) {
            return "@forelogin";
        }
        String ridStr = request.getParameter("rid");
        if (ridStr == null || ridStr.isEmpty()) {
            return "@foreuser";
        }
        int rid;
        try {
            rid = Integer.parseInt(ridStr);
        } catch (NumberFormatException e) {
            return "@foreuser";
        }
        /* 订单归属校验 + 状态校验：
           只能删除 ①自己名下的 ②状态为"未付款"的订单。
           这样前端禁用后，直接改 URL 也删不掉已付款或他人订单。 */
        java.util.List<Reserve> mine = reserveDAO.list(user.getId(), 0, Short.MAX_VALUE);
        Reserve target = null;
        for (Reserve r : mine) {
            if (r.getId() == rid) {
                target = r;
                break;
            }
        }
        if (target == null) {
            return "@foreuser"; // 不是自己的订单，默默忽略
        }
        if (!"未付款".equals(target.getStatus())) {
            request.setAttribute("deleteError", "只有未付款订单才能取消");
            return user(request, response, page); // 已付款/审核中的订单不允许取消
        }
        /* Bug E 修复：取消订单做软删除（status=已删除），而不是真删。
           需求书要求"查看预约记录"要显示已取消的订单，如果直接 delete from reserve
           就看不到了。但需要把关联的 stadiumplanitem 状态归还给"空闲"，释放资源。*/
        Reserve dummy = new Reserve();
        dummy.setId(rid);
        reserveItemDAO.fill(dummy);
        if (dummy.getReserveItemList() != null) {
            for (int i = 0; i < dummy.getReserveItemList().size(); i++) {
                ReserveItem ri = dummy.getReserveItemList().get(i);
                if (ri.getStadiumPlanItem() != null) {
                    stadiumPlanItemDAO.edit(ri.getStadiumPlanItem().getId(), "空闲");
                }
                // 订单项也硬删或保留都可以，这里保留一致：真删订单项（没历史需要）
                reserveItemDAO.delete(ri.getId());
            }
        }
        reserveDAO.edit(rid, "已删除");
        return "@foreuser";
    }

    /* ========== 评价模块新增方法 ========== */

    /**
     * 提交评价（POST）。只能评价：
     * ①自己名下的 ②已经"审核通过"（即使用过）的 ③尚未评价过的 订单。
     * URL: /forereviewAdd   参数：rid（订单id） score（1-5） content（文字）
     */
    public String reviewAdd(HttpServletRequest request, HttpServletResponse response, Page page) {
        User user = (User) request.getSession().getAttribute("user");
        if (user == null) {
            return "@forelogin";
        }
        String ridStr = request.getParameter("rid");
        String scoreStr = request.getParameter("score");
        String content = request.getParameter("content");
        if (ridStr == null || ridStr.isEmpty() || scoreStr == null || scoreStr.isEmpty()) {
            request.setAttribute("reviewError", "缺少订单号或评分");
            return user(request, response, page);
        }
        int rid, score;
        try {
            rid = Integer.parseInt(ridStr);
            score = Integer.parseInt(scoreStr);
        } catch (NumberFormatException e) {
            request.setAttribute("reviewError", "订单号或评分格式错误");
            return user(request, response, page);
        }
        if (score < 1 || score > 5) {
            request.setAttribute("reviewError", "评分必须在 1-5 之间");
            return user(request, response, page);
        }
        if (content != null && content.length() > 1000) {
            request.setAttribute("reviewError", "评价内容不能超过 1000 字");
            return user(request, response, page);
        }
        // ①必须是自己的订单 ②必须是"审核通过"状态
        java.util.List<Reserve> mine = reserveDAO.list(user.getId(), 0, Short.MAX_VALUE);
        Reserve target = null;
        for (Reserve r : mine) {
            if (r.getId() == rid) {
                target = r;
                break;
            }
        }
        if (target == null) {
            request.setAttribute("reviewError", "订单不存在或不属于你");
            return user(request, response, page);
        }
        if (!"审核通过".equals(target.getStatus())) {
            request.setAttribute("reviewError", "只能评价已审核通过（使用过）的订单");
            return user(request, response, page);
        }
        // ③同一订单不能重复评价
        Review exist = reviewDAO.getByRid(rid);
        if (exist != null) {
            request.setAttribute("reviewError", "该订单已评价过，不能重复评价");
            return user(request, response, page);
        }
        // 从订单名称里推断 place id（target.name = 厨房名+厨位名，也可以从 reserveItem 反查，这里用更可靠的方式）
        int pid = -1;
        // 通过订单项反查 place id
        Reserve dummy = new Reserve();
        dummy.setId(rid);
        reserveItemDAO.fill(dummy);
        if (dummy.getReserveItemList() != null && !dummy.getReserveItemList().isEmpty()) {
            ReserveItem ri = dummy.getReserveItemList().get(0);
            if (ri.getStadiumPlanItem() != null) {
                StadiumPlan sp = new StadiumPlanDAO().get(ri.getStadiumPlanItem().getStadiumPlanId());
                if (sp != null && sp.getPlaceStadium() != null && sp.getPlaceStadium().getPlace() != null) {
                    pid = sp.getPlaceStadium().getPlace().getId();
                }
            }
        }
        if (pid < 0) {
            request.setAttribute("reviewError", "找不到对应的厨房信息");
            return user(request, response, page);
        }
        Review review = new Review();
        review.setPid(pid);
        review.setUid(user.getId());
        review.setRid(rid);
        review.setScore(score);
        review.setContent(content != null ? content : "");
        reviewDAO.add(review);

        request.setAttribute("reviewOk", "评价成功，感谢您的反馈！");
        return user(request, response, page);
    }

    /**
     * 查询某个厨房的所有评价（厨房介绍页用）。
     * URL: /forereviewList?pid=xxx
     */
    public String reviewList(HttpServletRequest request, HttpServletResponse response, Page page) {
        String pidStr = request.getParameter("pid");
        if (pidStr == null || pidStr.isEmpty()) {
            return "%invalid pid";
        }
        int pid;
        try {
            pid = Integer.parseInt(pidStr);
        } catch (NumberFormatException e) {
            return "%invalid pid";
        }
        java.util.List<Review> reviews = reviewDAO.listByPid(pid);
        double avg = reviewDAO.getAvgScore(pid);
        request.setAttribute("reviews", reviews);
        request.setAttribute("avgScore", avg);
        request.setAttribute("pid", pid);
        // 返回一个简单的文本（测试接口用），真正的厨房介绍页可以通过 introduce.jsp 引用
        return "%avg=" + avg + ",count=" + reviews.size();
    }


    //通知页
    public String news(HttpServletRequest request, HttpServletResponse response, Page page) {
        request.setAttribute("where", "news.jsp");

        List<News> newsList = newsDAO.list();
        request.setAttribute("newsList", newsList);
        return "news.jsp";
    }

    public String newsShow(HttpServletRequest request, HttpServletResponse response, Page page) {
        request.setAttribute("where", "news.jsp");

        int id = Integer.parseInt(request.getParameter("nid"));
        News news = newsDAO.get(id);
        request.setAttribute("news", news);
        return "newsShow.jsp";
    }

}
