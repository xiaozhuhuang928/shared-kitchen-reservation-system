
<%@ page contentType="text/html; charset=UTF-8" language="java" %>
<%@ taglib uri="http://java.sun.com/jsp/jstl/core" prefix="c" %>
<%@ include file="include/fore/foreHeader.jsp"%>
<link rel="stylesheet" href="css/fore/register.css">
</head>
<%@ include file="include/fore/foreNavigator.jsp"%>
<title>注册</title>
<script src="js/fore/register.js"></script><%--引入了一个名为register.js的JavaScript文件--%>
<script>
    $(function () {
        <%--条件判断：使用JSTL的<c:if>标签检查是否存在错误消息（${msg}）。如果有，则将--%>
        <%--    错误消息填充到页面中的<span class="errorMessage">元素，并使错误消息框可见。--%>
        <c:if test="${!empty msg}">
        $("span.errorMessage").html("${msg}");
        $("div.registerErrorMessageDiv").css("visibility","visible");
        </c:if>
    })
</script>



<%--使用多个<div>元素创建了带有背景图片和玻璃效果的注册界面。--%>
        <div class="content">
            <div class="login_wrapper" style="background-image:url('image/fore/main.jpg'); background-repeat: no-repeat; margin-top: 10px">
                <div class="glass" style="height: 470px"></div>
                <div class="login_content">
                    <form role="form" method="post" action="foreregister" class="registerForm">
                        <h5 class="login-text">注册账号</h5>

                        <div class="registerErrorMessageDiv" style="margin: 3px">
                            <div class="alert" role="alert">
                                <span class="errorMessage" style="color: red"></span>
                            </div>
                        </div>

                        <div style="margin-top: 17px;">
                            <div class="login-item form-group">
                                E-mail:<%--    type="email"要求用户提供电子邮件地址。--%>
                                <input type="email" class="form-control" id="email" name="email" placeholder="邮箱名" autocomplete="email" required>
                            </div>
                            <div class="login-item form-group">
                                用户名:<%--      要求用户提供6到16位字符长度的用户名。--%>
                                <%-- Bug 修复：补 id="name" 和 autocomplete="username"，与 login.jsp 保持一致，
                                     否则浏览器无法识别用户名框，会把邮箱框当成用户名框自动填充。--%>
                                <input type="text" class="form-control" id="name" name="name" placeholder="请输入6-16位字符" autocomplete="username" required  title="帐号应为6-16位">
                            </div>
                            <div class="login-item form-group">
                                密码:
                                <input type="password" class="form-control" name="password" placeholder="请输入密码" autocomplete="new-password" required id="pwd1">
                            </div>
                            <div class="login-item form-group">
                                确认密码:
                                <input type="password" class="form-control" placeholder="请确认密码" required id="pwd2" onkeyup="validate()">
                                <%--    用户在该字段中键入内容时，都会触发onkeyup事件，调用validate()函数进行验证。--%>
                                <%--    onkeyup：在敲击键盘时验证。/调用该方法"validate()"验证，即会对表单数据按照验证规则进行验证，--%>
                                <%--     如果有验证失败的情况，会返回 false并提示错误信息。如果所有验证规则都通过，返回true 并提交数据。--%>
                                <span id="tishi"></span>
                                <%--     用于显示验证结果（如“密码不一致”或“密码一致”）。--%>
                            </div>
                            <div class="login-item form-group d-flex justify-content-around">
                                <div class="btn-group">
                                    <%--    使用Button按钮来请求服务，包括“注册”和“重置”按钮，分别用于提交表单和重置输入内容。--%>
                                    <button type="submit" class="btn btn-primary" id="submit">&nbsp;&nbsp;注册&nbsp;&nbsp;</button>
                                        <%--    submit将表单提交--%>
                                </div>
                                <div class="btn-group">
                                    <button type="reset" class="btn btn-primary" onclick="resetpwd()">&nbsp;&nbsp;重置&nbsp;&nbsp;</button>
                                    <%--   type="reset"重置按钮清空表格所填信息--%>
                                </div>
                            </div>
                        </div>
                    </form>
                </div>
            </div>
        </div>

    </div>
</div>
<%@ include file="include/fore/foreFooter.jsp"%>
<%--实现方式--%>
<%--这段代码实现了以下功能：--%>

<%--模块化设计：通过<%@ include ... %>指令引入公共组件，确保了不同页面之间的一致性和可维护性。--%>
<%--动态内容生成：利用JSTL标签库（特别是<c:if>）来动态生成错误消息，根据服务器端提供的数据模型${msg}来填充实际内容。--%>
<%--    视觉效果增强：借助自定义CSS样式和背景图片，构建了美观且响应式的注册界面。--%>
<%--    用户交互支持：提供了实时密码验证功能，增强了用户体验；并通过JavaScript实现错误消息的动态显示--%>