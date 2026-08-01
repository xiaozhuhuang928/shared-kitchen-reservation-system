<%--
  Created by IntelliJ IDEA.
  User: Jerry
  Date: 2018/12/16
  Time: 14:37
  To change this template use File | Settings | File Templates.
--%>
<%@ page contentType="text/html; charset=UTF-8" language="java" %>
<%@ taglib uri="http://java.sun.com/jsp/jstl/core" prefix="c"%>
<%@ include file="../include/admin/adminHeader.jsp"%>
<%@ include file="../include/admin/adminNavigator.jsp"%>


<script>
    $(function () {
        $("#addForm").submit(function () {
            if (!checkEmpty("name", "厨位名称"))
                return false;
            if (!checkEmpty("num", "厨位数量"))
                return false;
            if (!checkEmpty("fare", "厨位费用"))
                return false;
            return true;
        });
    });

</script>

<title>厨位管理</title>

<div class="workingArea">

    <ol class="breadcrumb">
        <li><a href="admin_place_list">厨房管理</a></li>
        <li>${place.name}</li>
        <li><a href="admin_placeStadium_list?pid=${place.id}">厨位管理</a></li>
    </ol>

    <div class="listDataTableDiv">
        <table class="table table-striped table-bordered table-hover table-condensed">
            <thead>
            <tr class="success">
                <th>厨位号</th>
                <th>费用/小时</th>
                <th>编辑</th>
                <th>删除</th>
            </tr>
            </thead>
            <tbody>
            <c:forEach items="${placeStadiums}" var="ps">

                <tr>
                    <td>${ps.name}</td>
                    <td>${ps.fare}</td>
                    <td><a href="admin_placeStadium_edit?id=${ps.id}&pid=${place.id}"><span class="glyphicon glyphicon-edit"></span></a></td>
                    <td><a deleteLink="true" href="admin_placeStadium_delete?id=${ps.id}&pid=${place.id}"><span class="glyphicon glyphicon-trash"></span></a></td>
                </tr>

            </c:forEach>
            </tbody>
        </table>
    </div>


    <div class="panel panel-warning addDiv">
        <div class="panel-heading">新增厨位</div>
        <div class="panel-body">
            <form method="post" id="addForm" action="admin_placeStadium_add?pid=${place.id}" enctype="multipart/form-data">
                <table class="addTable">
                    <tr>
                        <td>厨位名称</td>
                        <td><input id="name" name="name" type="text" class="form-control"/></td>
                    </tr>
                    <tr>
                        <td>厨位费用/小时</td>
                        <td>
                            <input id="fare" name="fare" type="text" class="form-control" />
                        </td>
                    </tr>
                    <tr class="submitTR">
                        <td colspan="2" align="center">
                            <button type="submit" class="btn btn-success">提交</button>
                        </td>
                    </tr>
                </table>
            </form>
        </div>
    </div>
</div>

<%@include file="../include/admin/adminFooter.jsp"%>
