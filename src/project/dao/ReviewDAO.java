package project.dao;

import project.bean.Review;
import project.util.DBUtil;

import java.sql.*;
import java.util.ArrayList;
import java.util.List;

/**
 * 评价 DAO：负责对 review 表做增删查改。
 * 小白讲解：
 * - add      ：新增一条评价
 * - listByPid：查某个厨房下所有评价（厨房介绍页展示评分评论用）
 * - listByUid：查某个用户写过的所有评价（个人中心用）
 * - getByRid ：查某个订单对应的评价（同一订单只能评价一次）
 * - getAvgScore：查某个厨房的平均分（展示星评用）
 */
public class ReviewDAO {

    /** 新增评价，自动把自增 id 回填到 bean */
    public void add(Review bean) {
        String sql = "insert into review(pid, uid, rid, score, content) values(?,?,?,?,?)";
        try (Connection c = DBUtil.getConnection();
             PreparedStatement ps = c.prepareStatement(sql, Statement.RETURN_GENERATED_KEYS)) {
            ps.setInt(1, bean.getPid());
            ps.setInt(2, bean.getUid());
            ps.setInt(3, bean.getRid());
            ps.setInt(4, bean.getScore());
            ps.setString(5, bean.getContent());
            ps.execute();
            ResultSet rs = ps.getGeneratedKeys();
            if (rs.next()) {
                bean.setId(rs.getInt(1));
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
    }

    /** 根据订单 id 查评价，用于判断一个订单是否已评价过 */
    public Review getByRid(int rid) {
        Review bean = null;
        String sql = "select * from review where rid=?";
        try (Connection c = DBUtil.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setInt(1, rid);
            ResultSet rs = ps.executeQuery();
            if (rs.next()) {
                bean = fillFromRow(rs);
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
        return bean;
    }

    /** 查询某个厨房（place）下的所有评价，最新的放前面 */
    public List<Review> listByPid(int pid) {
        List<Review> list = new ArrayList<>();
        String sql = "select * from review where pid=? order by id desc limit 0,1000";
        try (Connection c = DBUtil.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setInt(1, pid);
            ResultSet rs = ps.executeQuery();
            while (rs.next()) {
                list.add(fillFromRow(rs));
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
        return list;
    }

    /** 查询某个用户下的所有评价 */
    public List<Review> listByUid(int uid) {
        List<Review> list = new ArrayList<>();
        String sql = "select * from review where uid=? order by id desc limit 0,1000";
        try (Connection c = DBUtil.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setInt(1, uid);
            ResultSet rs = ps.executeQuery();
            while (rs.next()) {
                list.add(fillFromRow(rs));
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
        return list;
    }

    /** 计算某个厨房的平均分，没评价返回 0 */
    public double getAvgScore(int pid) {
        String sql = "select avg(score) from review where pid=?";
        try (Connection c = DBUtil.getConnection();
             PreparedStatement ps = c.prepareStatement(sql)) {
            ps.setInt(1, pid);
            ResultSet rs = ps.executeQuery();
            if (rs.next()) {
                double v = rs.getDouble(1);
                if (!rs.wasNull()) {
                    // 保留 1 位小数
                    return Math.round(v * 10.0) / 10.0;
                }
            }
        } catch (SQLException e) {
            e.printStackTrace();
        }
        return 0.0;
    }

    /** 把一行 ResultSet 包装成 Review 对象，公共方法避免重复写 */
    private Review fillFromRow(ResultSet rs) throws SQLException {
        Review bean = new Review();
        bean.setId(rs.getInt("id"));
        bean.setPid(rs.getInt("pid"));
        bean.setUid(rs.getInt("uid"));
        bean.setRid(rs.getInt("rid"));
        bean.setScore(rs.getInt("score"));
        bean.setContent(rs.getString("content"));
        bean.setCreateTime(rs.getTimestamp("create_time"));
        // 顺手把 place / user 对象也装一下，方便 JSP 显示
        bean.setPlace(new PlaceDAO().get(bean.getPid()));
        bean.setUser(new UserDAO().get(bean.getUid()));
        return bean;
    }
}
