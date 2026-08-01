package project.bean;

import java.sql.Timestamp;

/**
 * 评价实体类（小白讲解）：
 * 一条评价 = 一个用户对一个厨房（场地）的打分+文字，且必须基于一个已使用过的订单。
 * id       ：评价主键
 * pid      ：被评价的场地（厨房）id，对应 place 表
 * uid      ：评价人 id，对应 user 表
 * rid      ：关联的预约订单 id，对应 reserve 表（防止用户评价没去过的厨房）
 * score    ：评分 1-5 分
 * content  ：评价文字内容
 * createTime：评价时间
 */
public class Review {
    private int id;
    private int pid;
    private int uid;
    private int rid;
    private int score;
    private String content;
    private Timestamp createTime;

    // 方便显示时带出对象名称
    private Place place;
    private User user;
    private Reserve reserve;

    public int getId() {
        return id;
    }

    public void setId(int id) {
        this.id = id;
    }

    public int getPid() {
        return pid;
    }

    public void setPid(int pid) {
        this.pid = pid;
    }

    public int getUid() {
        return uid;
    }

    public void setUid(int uid) {
        this.uid = uid;
    }

    public int getRid() {
        return rid;
    }

    public void setRid(int rid) {
        this.rid = rid;
    }

    public int getScore() {
        return score;
    }

    public void setScore(int score) {
        this.score = score;
    }

    public String getContent() {
        return content;
    }

    public void setContent(String content) {
        this.content = content;
    }

    public Timestamp getCreateTime() {
        return createTime;
    }

    public void setCreateTime(Timestamp createTime) {
        this.createTime = createTime;
    }

    public Place getPlace() {
        return place;
    }

    public void setPlace(Place place) {
        this.place = place;
    }

    public User getUser() {
        return user;
    }

    public void setUser(User user) {
        this.user = user;
    }

    public Reserve getReserve() {
        return reserve;
    }

    public void setReserve(Reserve reserve) {
        this.reserve = reserve;
    }
}
