-- 评价模块建表 SQL（已存在则跳过）
use project;

create table if not exists review (
    id int(11) not null AUTO_INCREMENT,
    pid int(11) not null comment '被评价的场地（厨房）id',
    uid int(11) not null comment '评价用户id',
    rid int(11) not null comment '关联订单id（只能评价使用过的订单）',
    score int(11) not null comment '评分：1-5 分',
    content varchar(1024) DEFAULT NULL comment '评价文字内容',
    create_time timestamp DEFAULT CURRENT_TIMESTAMP comment '评价时间',
    PRIMARY KEY(id),
    KEY idx_pid (pid),
    KEY idx_uid (uid)
) ENGINE=InnoDB DEFAULT CHARSET=utf8;
