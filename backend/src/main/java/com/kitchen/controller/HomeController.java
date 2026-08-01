package com.kitchen.controller;

import com.kitchen.common.Result;
import com.kitchen.entity.News;
import com.kitchen.entity.Place;
import com.kitchen.mapper.NewsMapper;
import com.kitchen.mapper.PlaceMapper;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.web.bind.annotation.*;

import java.util.*;

/**
 * 首页 Controller：提供首页数据和厨房列表。
 */
@RestController
@RequestMapping("/api")
public class HomeController {

    @Autowired
    private PlaceMapper placeMapper;
    @Autowired
    private NewsMapper newsMapper;

    /** 首页数据：厨房列表（前5个）+ 公告列表（前5个） */
    @GetMapping("/home")
    public Result<?> home() {
        Map<String, Object> data = new HashMap<>();
        // 查询前 5 个厨房
        List<Place> places = placeMapper.selectList(null);
        if (places.size() > 5) {
            places = places.subList(0, 5);
        }
        data.put("places", places);
        // 查询前 5 条公告
        List<News> news = newsMapper.selectList(null);
        if (news.size() > 5) {
            news = news.subList(0, 5);
        }
        data.put("news", news);
        return Result.success(data);
    }

    /** 所有厨房列表（厨房介绍页用） */
    @GetMapping("/places")
    public Result<?> places() {
        List<Place> placeList = placeMapper.selectList(null);
        return Result.success(placeList);
    }
}
