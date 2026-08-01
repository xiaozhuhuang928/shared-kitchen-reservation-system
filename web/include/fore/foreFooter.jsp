<%@ page language="java" contentType="text/html; charset=UTF-8"
         pageEncoding="UTF-8" isELIgnored="false"%>


<div class="modal " id="loginModal" tabindex="-1" role="dialog" >
    <div class="modal-dialog loginDivInProductPageModalDiv">
        <div class="modal-content">
            <div class="loginDivInProductPage">
                <%-- Bug 修复：给登录弹窗加上 <form> 标签。
                     原来没有 form 包裹，导致这些 input 的 name="name"/name="password"
                     会和注册页面/登录页面的表单字段混淆，浏览器自动填充时把邮箱当用户名。 --%>
                <form action="forelogin" method="post">

                <div class="alert" style="padding: 5px">
                    <span class="errorMessage" style="color: red;"></span>
                </div>


                <div class="login_acount_text">账户登录</div>
                <div class="loginInput " >
                            <span class="loginInputIcon ">
                                <span class=" glyphicon glyphicon-user"></span>
                            </span>
                    <input id="name" name="name"  type="text" placeholder="用户名" autocomplete="username">
                </div>

                <div class="loginInput " >
                            <span class="loginInputIcon ">
                                <span class=" glyphicon glyphicon-lock"></span>
                            </span>
                    <%-- Bug 修复：原来有两个 type 属性（type="password" 和 type="text"），
                         重复属性会被忽略取第一个，但这是错的，应该只有 type="password"。 --%>
                    <input id="password" name="password"  type="password" placeholder="密码" autocomplete="current-password">
                </div>
                <div>
                    <a href="register.jsp" class="pull-right">免费注册</a>
                </div>
                <div style="margin-top:20px">
                    <button class="btn btn-block redButton loginSubmitButton" type="submit">登录</button>
                </div>

                </form>
            </div>
        </div>
    </div>
</div>

<div class="modal" id="deleteConfirmModal" tabindex="-1" role="dialog" >
    <div class="modal-dialog deleteConfirmModalDiv">
        <div class="modal-content">
            <div class="modal-header">
                <button data-dismiss="modal" class="close" type="button"><span aria-hidden="true">×</span><span class="sr-only">Close</span></button>
                <h4 class="modal-title">确认删除？</h4>
            </div>
            <div class="modal-footer">
                <button data-dismiss="modal" class="btn btn-default" type="button">关闭</button>
                <button class="btn btn-primary deleteConfirmButton" id="submit" type="button">确认</button>
            </div>
        </div>
    </div>
</div>



<div id="footer" style="height: 50px;
    background-color: transparent;
	line-height: 50px;
	color: black;
	clear: both;">
    <p class="text-center">designed by 第八组</p>
</div>

</body>
</html>