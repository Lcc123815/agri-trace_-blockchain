/* =============================================================================
   农产品溯源管理系统 —— 数据库脚本（第六部分：安全性与运维）
   内容：账号权限划分（最小权限原则）、备份与恢复、慢查询与审计建议
   说明：本脚本属于可选执行项，需要 MySQL 的 CREATE USER / GRANT 权限；
        如果是在共享数据库或学校机房环境中，请先确认账号权限再执行。
   ============================================================================= */

USE `agri_trace`;

/* -----------------------------------------------------------------------------
   一、账号与权限：按角色拆分，避免应用账号拥有 DROP/ALTER 权限
     trace_app  —— 后端服务账号：增删改查业务表 + 执行存储过程
     trace_bi   —— 报表/大屏账号：只读，且只能读视图
   ----------------------------------------------------------------------------- */
DROP USER IF EXISTS 'trace_app'@'localhost';
DROP USER IF EXISTS 'trace_bi'@'localhost';

CREATE USER 'trace_app'@'localhost' IDENTIFIED BY 'TraceApp@2026';
GRANT SELECT, INSERT, UPDATE, DELETE ON `agri_trace`.* TO 'trace_app'@'localhost';
GRANT EXECUTE ON PROCEDURE `agri_trace`.`sp_create_batch`  TO 'trace_app'@'localhost';
GRANT EXECUTE ON PROCEDURE `agri_trace`.`sp_trace_batch`   TO 'trace_app'@'localhost';
GRANT EXECUTE ON PROCEDURE `agri_trace`.`sp_append_block`  TO 'trace_app'@'localhost';

CREATE USER 'trace_bi'@'localhost' IDENTIFIED BY 'TraceBi@2026';
GRANT SELECT ON `agri_trace`.`v_batch_overview`    TO 'trace_bi'@'localhost';
GRANT SELECT ON `agri_trace`.`v_batch_timeline`    TO 'trace_bi'@'localhost';
GRANT SELECT ON `agri_trace`.`v_base_output_stats` TO 'trace_bi'@'localhost';
GRANT SELECT ON `agri_trace`.`v_quality_fail_list` TO 'trace_bi'@'localhost';

FLUSH PRIVILEGES;

/* 查看授权结果 */
SHOW GRANTS FOR 'trace_app'@'localhost';
SHOW GRANTS FOR 'trace_bi'@'localhost';

/* -----------------------------------------------------------------------------
   二、备份与恢复（在操作系统命令行执行，不属于 SQL 语句，此处仅作说明）
   -----------------------------------------------------------------------------
   -- 全库备份（结构 + 数据）
   mysqldump -uroot -p --single-transaction --routines --triggers \
             --default-character-set=utf8mb4 agri_trace > agri_trace_backup.sql

   -- 仅备份结构（交付/评审用）
   mysqldump -uroot -p --no-data --routines --triggers agri_trace > agri_trace_schema_only.sql

   -- 恢复
   mysql -uroot -p --default-character-set=utf8mb4 agri_trace < agri_trace_backup.sql

   -- 建议策略：每日 02:00 全量备份 + binlog 增量，保留 30 天；
   --          溯源数据属于"只增不改"的存证型数据，备份文件应与数据库异地存放。
   ----------------------------------------------------------------------------- */

/* -----------------------------------------------------------------------------
   三、性能与运维要点（说明性内容）
     1. 本库数据量特征：批次表增长慢、种植/加工/质检/销售明细增长快，
        因此明细表统一使用 BIGINT 主键，并按 (batch_id, 时间) 建复合索引；
     2. 消费者溯源查询走 v_batch_timeline / sp_trace_batch，均为"按 batch_no 单点查询"，
        已由 uk_batch_no 唯一索引支撑；
     3. 后台统计走 v_base_output_stats 等视图，建议配合 Redis 缓存 5 分钟；
     4. 开启慢查询日志：slow_query_log=ON，long_query_time=1，
        每月分析一次 slow log，重点关注 quality_inspection 的全表扫描。
   ----------------------------------------------------------------------------- */