/**
 * 订单实体类：
 *
 */

package project.bean;

import java.sql.Time;
import java.sql.Timestamp;
import java.util.Date;
import java.util.List;

public class Reserve {
    private int id;
    private Date time;
    private String name;
    private int fare;
    private String status;
    private int personCount;  // 预约人数（需求书要求填写）
    private String contact;   // 联系方式（需求书要求填写）
    private Place place;
    private PlaceStadium placeStadium;
    private User user;
    private List<ReserveItem> reserveItemList;

    public int getId() {
        return id;
    }

    public void setId(int id) {
        this.id = id;
    }

    public Date getTime() {
        return time;
    }

    public void setTime(Date time) {
        this.time = time;
    }

    public String getName() {
        return name;
    }

    public void setName(String name) {
        this.name = name;
    }

    public int getFare() {
        return fare;
    }

    public void setFare(int fare) {
        this.fare = fare;
    }

    public String getStatus() {
        return status;
    }

    public void setStatus(String status) {
        this.status = status;
    }

    /** 获取预约人数 */
    public int getPersonCount() {
        return personCount;
    }

    /** 设置预约人数 */
    public void setPersonCount(int personCount) {
        this.personCount = personCount;
    }

    /** 获取联系方式 */
    public String getContact() {
        return contact;
    }

    /** 设置联系方式 */
    public void setContact(String contact) {
        this.contact = contact;
    }

    public Place getPlace() {
        return place;
    }

    public void setPlace(Place place) {
        this.place = place;
    }

    public PlaceStadium getPlaceStadium() {
        return placeStadium;
    }

    public void setPlaceStadium(PlaceStadium placeStadium) {
        this.placeStadium = placeStadium;
    }

    public User getUser() {
        return user;
    }

    public void setUser(User user) {
        this.user = user;
    }

    public List<ReserveItem> getReserveItemList() {
        return reserveItemList;
    }

    public void setReserveItemList(List<ReserveItem> reserveItemList) {
        this.reserveItemList = reserveItemList;
    }
}
