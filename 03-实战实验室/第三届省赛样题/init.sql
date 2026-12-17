-- 第三届省赛样题 · 数据库初始化（对应官方附录 1）
-- 官方原版没有主键；这里加上，才能让 ON DUPLICATE KEY UPDATE 生效（缓存/去重加分项）

create database if not exists test;
use test;

create table if not exists RdsKillsTest (
  id    varchar(255) not null,
  value varchar(255),
  primary key (id)
) engine=InnoDB default charset=utf8mb4;

insert into RdsKillsTest(id, value) values ('demo', 'hello-gameday')
  on duplicate key update value = values(value);
