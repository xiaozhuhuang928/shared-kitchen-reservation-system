
<%@ page contentType="text/html; charset=UTF-8" language="java" %>
<%@ taglib uri="http://java.sun.com/jsp/jstl/core" prefix="c" %>
<%@ include file="include/fore/foreHeader.jsp"%>
<link rel="stylesheet" href="css/fore/introduce.css"><%--链接外部CSS文件introduce.css--%>
<style>
dd{
    cursor: pointer;
}
.row-fluid{
    background-color: white;
}
p,span,h1,h2,h3{
    background-color: white;
}
#menu3 li{
    font-size: 14px;
    text-align: left;
    margin: 8px;
    display: block;/*转换为块状元素*/
}


</style>
</head>
<%@ include file="include/fore/foreNavigator.jsp"%><%--/引入其他JSP文件，这里包含了--%>
<%--头部（header）和导航栏（navigator），以及底部（footer）--%>
<title>个人中心</title>

<script>
    function jump(id) {// jump(id)改变菜单项的样式
        var tmp = document.getElementsByTagName("dd");
        for (var i = 0; i < tmp.length; i++) {
            tmp[i].style.backgroundColor = "white";
            tmp[i].style.color = "";
        }
        id.style.backgroundColor = "#007bff";
        id.style.color = "white";
        document.getElementById("where").innerText = id.innerText;
        document.getElementById("menu1").style.display = "none";
        document.getElementById("menu2").style.display = "none";
        document.getElementById("menu3").style.display = "none";
        document.getElementById("menu"+id.id.toString()).style.display = "";
    }

    function checkDelete(status) {// checkDelete(status)确认订单删除操作
        if (status != '未付款') {
            alert("抱歉，付款后无法删除订单！");
            return false;
        }

        var ret = window.confirm("确认是否删除该订单？");
        return ret;
    }
</script>

<!-- tab标签开始 -->
<div id="wrapper" style="margin-top: 20px">


    <div class="sub-nav" id="sub-nav" style="min-height: 670px; width: 180px"><%--        sub-nav左边的子导航栏--%>
        <dl style="background-color: #fff;"><%--            dl为定义列表--%>
            <dt>个人中心</dt><%--            dt为定义标题--%>
            <dd id="1" style="background-color: #007bff; color: white; border-bottom: 1px solid #ddd" onclick="jump(this)">订单管理</dd><%--   dd为定义描述--%>
            <%--            onclick="jump(this)"实现了用户界面中的交互逻辑--%>
            <dd id="2" style="background-color: white;border-bottom: 1px solid #ddd" onclick="jump(this)">预约规则</dd>
            <dd id="3" style="background-color: white;border-bottom: 1px solid #ddd" onclick="jump(this)">个人信息</dd>
        </dl>
        <div class="img-box" >
            <img src="image/fore/sub-img.jpg" style="padding-top: 70px; background-color: white" width="178" height="300" />
        </div>
    </div>

    <div class="sub-content-con" style="width: 900px;min-height: 598px; background-color: white"><%--        右边的内容区（sub-content-con）--%>
        <div class="position-bar">
            当前位置：个人中心&nbsp;>&nbsp;<span id="where" style="background-color: #f0f0f0">订单管理</span>
        </div>

        <!-- 订单内容 -->
        <div style="padding: 12px;" id="menu1">
            <div class="reserveList">
                <!--总表头部-->
                <table class="orderListTitleTable">
                    <tr><%-- <tr> 标签：代表表格中的一行--%>
                        <td width="70px">厨房</td><%--    <td> 标签：代表表格中的一个单元格--%>
                        <td width="350px">预约时间</td>
                        <td width="70px">价格</td>
                        <td width="60px">缴费</td>
                    </tr>
                </table>


                <c:forEach items="${reserveList}" var="r">
                    <table class="orderListItemTable" >

                    <!--订单头-->
                    <tr class="orderListItemFirstTR">
                        <td colspan="2"><%--      横跨两列的表格--%>
                            <b><fmt:formatDate value="${r.time}" pattern="yyyy-MM-dd HH:mm:ss" /> </b>
                            <span style="background-color: #f0f0f0">订单号：${r.id}</span>
                        </td>
                        <td colspan="1"></td><%--     横跨一列的表格--%>
                            <%--    colspan 属性-表格单元横跨两列的表格；rowspan横跨三行的表头单元格--%>
                        <td class="orderItemDeleteTD">
                            <a href="foredeleteReserve?rid=${r.id}" onclick="return checkDelete('${reserve.status}')"><span class="orderListItemDelete glyphicon glyphicon-trash"></span></a></span>
                                <%--                           用一个超链接（<a>标签），创建一个可点击的删除按钮，该按钮指向执行订单删除操作--%>
                                <%--                            href指定了当用户点击链接时浏览器将要访问的URL--%>
                                <%--                            foredeleteReserve?rid=${r.id}，其中${r.id}是一个JSP表达式，它会在页面渲染时被替换为实际的订单ID。--%>
                        </td>
                    </tr>

                    <!--订单内容-->

                    <c:forEach items="${r.reserveItemList}" var="reserveItem" varStatus="st">
                        <%--    遍历${r.reserveItemList}集合，即当前订单的所有预约项。--%>
                        <%--    使用<c:forEach>遍历reserveList对象，其中循环的信息${r.reserveItemList}，--%>
                        <%--    reserveItem定义为当前条目的变量名称，st为循环状态的变量名称--%>
                        <tr class="orderItemTR"><%--             为每个预约项创建一个新的表格行 tr定义表格的一行。--%>
                            <td class="orderItemProductInfoPartTD">${reserveItem.stadiumPlanItem.name}</td>
 <%--                            显示预约项所属厨房名称，使用${reserveItem.stadiumPlanItem.name}获取。td定义表格的单元格。--%>
                            <td class="orderItemProductInfoPartTD">${reserveItem.stadiumPlanItem.beg}~${reserveItem.stadiumPlanItem.end}</td>
   <%--                            显示预约的时间段，从${reserveItem.stadiumPlanItem.beg}到${reserveItem.stadiumPlanItem.end}。--%>

                            <c:if test="${st.count == 1}"><%--      条件判断 确保价格和支付状态只在第一次迭代时显示一次，即使该订单有多个预约项。--%>
                                <td valign="center" rowspan="${fn:length(r.reserveItemList)}" class="orderListItemNumberTD orderItemOrderInfoPartTD" width="100px">
<%--                                    使用rowspan="${fn:length(r.reserveItemList)}"使单元格跨越所有相关预约项的数量行，保证价格信息垂直居中且与所有预约项对齐。--%>
                                    <span class="orderListItemNumber">${r.fare}元</span><%--        ${r.fare}元显示订单总金额。--%>
                                </td>
                                <td valign="center" rowspan="${fn:length(r.reserveItemList)}" class="orderListItemNumberTD orderItemOrderInfoPartTD" width="100px">
<%--                                    （r.status）支付状态显示--%>
                                    <c:if test="${r.status eq '未付款'}"><%--       未付款：提供一个链接，允许用户点击进行支付。--%>
                                        <a href="foreuserPay?rid=${r.id}" ><span class="glyphicon glyphicon-ok"></span></a>
                                    </c:if>
                                    <c:if test="${r.status eq '审核中'}"><%--   审核中：显示“支付成功,审核中”。--%>
                                        <span>支付成功,审核中</span>
                                    </c:if>
                                    <c:if test="${r.status eq '审核通过'}"><%-- 审核通过：显示“审核通过”。--%>
                                        <span>审核通过</span>
                                    </c:if>
                                    <c:if test="${r.status eq '审核未通过'}"><%--   审核未通过：提供一个链接或按钮，提示用户可以点击申请退款。--%>
                                        <a href="#" style="cursor: pointer"><span>审核未通过，点击退款</span></a>
                                    </c:if>
                                </td>
                            </c:if>
                        </tr>
                    </c:forEach>

                    </table>
                </c:forEach>

            </div>
        </div>

        <!--预约规则-->
        <div style="padding: 12px;background-color: white; display: none" id="menu2">
            <div class="row-fluid" style="background-color: white;"><%--       class="row-fluid"：用于创建流式布局，使得内容可以根据屏幕大小自动调整宽度。背景色被设置为白色以确保阅读体验。--%>
                <h3>厨房预约系统须知</h3>
                <p style="line-height:20px;margin-bottom:10px;">
                    共享厨房使用规则
                </p>

                <p style="line-height:20px;margin-bottom:10px;">
                    安全规定:

                    禁止私自改动电器设备:未经管理人员同意，不得擅自拆卸或改装厨房内的任何电器设备。

                    使用电器前检查:使用任何电器前，请确保其处于良好工作状态。如有损坏，请立即通知管理人员。

                    火源管理:使用燃气灶具时要确保通风良好，使用完毕后必须关闭气源。

                    禁止使用易燃易爆物品:厨房内禁止存放和使用易燃易爆物品。
                </p>

                <p style="line-height:20px;margin-bottom:10px;">
                    卫生与清洁:

                    个人用品标识:所有带入厨房的个人用品需贴上标签，以免混淆。

                    公共餐具清洗:使用完公共餐具后，需彻底清洗并放回指定位置。

                    垃圾分类:严格按照当地垃圾分类标准处理垃圾，厨余垃圾与其他垃圾分开投放。
                </p>

                <p style="line-height:20px;margin-bottom:10px;">
                    使用礼仪:

                    预约制度:使用厨房前需提前预约，避免时间冲突。

                    准时使用:请按照预约时间到达并离开，如需延长使用时间，请提前申请。

                    尊重他人:在厨房内保持礼貌，尊重其他使用者，避免大声喧哗。

                    节约资源:合理使用水电等资源，避免浪费。
                </p>

                <p style="line-height:20px;margin-bottom:10px;">
                    特别注意事项:

                    宠物禁入:厨房内禁止带入宠物，以保证卫生条件。

                    遵守规定:违反上述规则者，将视情节严重程度给予警告、罚款直至取消使用资格。

                    希望这些规则能够帮助维护共享厨房的良好秩序，为每一位使用者提供一个安全、卫生、和谐的环境。如果有特殊情况或需要进一步的帮助，请随时联系管理员.
                </p>
            </div>
        </div>

        <!--个人信息-->
        <div style="padding: 12px; background-color: white; display: none" id="menu3">
            <div id="userInfoForm" style="background-color: white;margin: 20px 260px;  color: #333333;">
                <img src="image/fore/moren.png" style="width: 110px;margin-left:75px;margin-bottom: 20px">
                <form action="foreuseredit"><%--     指定了表单提交的目标URL，即处理用户信息更新请求的服务器端脚本路径。--%>
                    <ul style="list-style: none"><%--       无序列表 (<ul>) 包含两个列表项 (<li>)，分别用于显示用户名和邮箱字段。--%>
                        <li><%--      使用<span>标签显示“用户名:”，并通过${user.name}表达式动态插入当前用户的名称。--%>
                            <span class="fh">用户名:</span>
                            <span style="padding-left: 15px">${user.name}</span>
                        </li>
                        <li>
                            <span class="fh">邮箱:</span>
                            <input style="margin-left: 25px" type="text" name="email" id="email" value="${user.email}"/>
                            <%--              提供了一个文本输入框 (<input>)，允许用户修改他们的邮箱地址。--%>
                            <%--                name="email" 和 id="email" 用于标识该输入框，value="${user.email}" 动态填充当前用户的邮箱值。--%>
                        </li>
                    </ul>
                    <div class="submitTR" style="margin-left: 108px; margin-top: 20px">
                        <td colspan="2">
                            <button type="submit" class="btn btn-success">保存</button>
 <%--    提交按钮 (<button type="submit">) 使用了Bootstrap类btn btn-success来应用样式，使其看起来像是一个绿色的成功按钮，点击后将触发表单提交动作。--%>
                        </td>
                    </div>
                </form>
            </div>
        </div>



    </div>


</div>



</div>
</div>

<%@include file="include/fore/foreFooter.jsp"%><%--引入外部文件：--%>


