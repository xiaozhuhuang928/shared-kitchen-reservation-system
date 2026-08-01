<%--首页--%>
<%@ page contentType="text/html; charset=UTF-8" language="java" %>
<%@ taglib uri="http://java.sun.com/jsp/jstl/core" prefix="c" %>
<%@ include file="include/fore/foreHeader.jsp"%>
<link rel="stylesheet" href="css/fore/home.css"><%--<link>标签引入了一个名为home.css的外部样式表。--%>
<style>/*使用<style>标签定义了一些特定于当前页面的CSS规则，主要用于布局和美化页面元素。*/
/*div开始*/
.index-cg-menu{
width:47%;
float:left;
}

.index-notice-menu{
width:47%;
float:right;
}

.index-cg-header{
font-size: 15px;
width: 100%;
height: 40px;
line-height: 50px;
border-bottom: 2px solid #3398ff;
color: #3398ff;
background-color: #f0f0f0;
font-weight: bold;
}

.index-neirong{
background-color: #fff;
padding: 1%;
min-height: 200px;
}

.index-cg-item{
height: 34px;
line-height: 34px;
clear: both;
margin-left: 20px;
border-bottom: 1px dashed #ced8df;
}
</style>
</head>
<%@ include file="include/fore/foreNavigator.jsp"%>
<%--通过JSP的nclude 指令引入了导航栏组件。--%>
<title>主页</title>

<%--轮播图--%>
            <div id="gym" class="carousel slide" data-ride="carousel">
                <%--       <div id="gym">是轮播图的主要容器--%>
                <%--      data-ride="carousel"：启动动画效果，用来自动启动轮播--%>
                <ul class="carousel-indicators">
                    <li data-target="#gym" data-slide-to="0" class="active"></li>
                    <li data-target="#gym" data-slide-to="1"></li>
                    <li data-target="#gym" data-slide-to="2"></li>
                </ul>

                <div class="carousel-inner" data-interval="100">
                    <div class="carousel-item active" style="height: 500px"><%--  第一张带有active类表示默认显示。--%>
                        <img src="image/fore/2.jpg" style="width: 100%; height: 100%">
                    </div>
                    <div class="carousel-item" style="height: 500px">
                        <img src="image/fore/3.jpg" style="width: 100%; height: 100%">
                    </div>
                    <div class="carousel-item" style="height: 500px">
                        <img src="image/fore/4.jpg" style="width: 100%; height: 500px">
                    </div>
                </div>

                <a class="carousel-control-prev" href="#gym" data-slide="prev"><%-- data-slide="prev"：向左--%>
                    <span class="carousel-control-prev-icon"></span>
                </a>
                <a class="carousel-control-next" href="#gym" data-slide="next"><%--   data-slide="next"：向右--%>
                    <span class="carousel-control-next-icon"></span>
                </a>
  <%--    <a class="carousel-control-prev">和<a class="carousel-control-next">提供了前后翻页的功能。--%>
            </div>

            <!-- 轮播结束 -->

            <div style="height: 250px;width: 100%; background-color: #f0f0f0">

                    <div class="index-cg-menu" style="width: 100%">
                        <div class="index-cg-header">厨房</div><%--  定义了厨房列表的标题。--%>
                        <div class="index-neirong"><%--  用于包裹厨房项目的具体内容。--%>
                            <c:forEach items="${places}" var="p"><%--        JSTL的<c:forEach>标签来循环处理遍历${places}集合中的每一个厨房位置对象p--%>
                                <div class="index-cg-item"><span style="color: #00AAEE">>>&nbsp;&nbsp;</span><a href="foreintroduce" style="color: #666;">${p.name}</a></div>
 <%--  并生成相应的链接条目。每个条目都包含一个箭头（>>）的图标和厨房名称的链接。--%>
                            </c:forEach>
                        </div>
                    </div>

            </div>

    </div>
</div>
<%@include file="include/fore/foreFooter.jsp"%><%--最后通过JSP的include指令引入了页脚组件。--%>

<%--实现方式--%>
<%--这段代码实现了以下功能：--%>
<%--模块化设计：通过JSP的include指令引入公共组件（如头部、导航栏、页脚），确保了不同页面之间的一致性和可维护性。--%>
<%--动态内容生成：利用JSTL标签库（特别是<c:forEach>）来动态生成厨房列表，根据服务器端提供的数据模型${places}来填充实际内容。--%>
<%--    视觉效果增强：借助Bootstrap框架的类和自定义CSS样式，构建了美观且响应式的轮播图和布局结构。--%>
<%--    用户交互支持：提供了轮播图的前后翻页按钮，增强了用户体验。--%>