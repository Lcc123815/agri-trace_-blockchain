/* =============================================================================
   农产品溯源管理系统 —— 数据库脚本（第七部分：事件调度 EVENT）
   说明：
     1. MySQL 的事件调度器（EVENT）由服务器按时间自动触发，用于把"周期性巡检"
        这类运维规则固化在数据库里，不依赖应用层的定时任务；
     2. 事件 1：每天凌晨扫描"已过预计收获日期但仍未采收/未加工"的批次，写入超期预警标记；
     3. 事件 2：每小时巡检质检明细，把"存在不合格检测项但仍未封存"的批次强制封存，
        作为 trg_qi_after_insert 触发器的兜底（例如历史数据补录、批量导入时绕过触发器）；
     4. 需要 EVENT_SCHEDULER=ON，脚本第一条语句负责开启。
   ============================================================================= */

USE `agri_trace`;

SET GLOBAL event_scheduler = ON;

DROP EVENT IF EXISTS `ev_overdue_batch_warn`;
DROP EVENT IF EXISTS `ev_quality_sweep`;

DELIMITER $$

/* -----------------------------------------------------------------------------
   E1. 超期批次预警：每天 02:00 执行
       规则：预计收获日期已过、状态仍为"种植中/待加工"的批次，在 remark 上打标，
            同一批次只打一次（已含标记则跳过），便于后台按"超期"筛选催办。
   ----------------------------------------------------------------------------- */
CREATE EVENT `ev_overdue_batch_warn`
ON SCHEDULE EVERY 1 DAY
STARTS DATE_ADD(CURDATE(), INTERVAL 1 DAY) + INTERVAL '2:00' HOUR_MINUTE
ON COMPLETION PRESERVE
ENABLE
COMMENT '每日扫描超期未采收批次并写入预警标记'
DO
BEGIN
    UPDATE `product_batch`
       SET `remark` = CONCAT(COALESCE(`remark`, ''), '【系统预警】已超预计收获日期')
     WHERE `expected_harvest_date` < CURDATE()
       AND `batch_status` IN ('种植中', '待加工')
       AND (`remark` IS NULL OR `remark` NOT LIKE '%【系统预警】%');
END$$

/* -----------------------------------------------------------------------------
   E2. 不合格批次封存兜底：每小时执行一次（整点）
       规则：只要质检明细中存在"不合格"行，而批次状态还不是"已封存/已售罄"，
            就立即改为"已封存"，确保不合格产品在任何写入路径下都无法继续流通。
   ----------------------------------------------------------------------------- */
CREATE EVENT `ev_quality_sweep`
ON SCHEDULE EVERY 1 HOUR
STARTS DATE_ADD(NOW(), INTERVAL 1 HOUR)
ON COMPLETION PRESERVE
ENABLE
COMMENT '每小时巡检质检明细，强制封存不合格批次'
DO
BEGIN
    UPDATE `product_batch` b
      JOIN (SELECT DISTINCT `batch_id`
              FROM `quality_inspection`
             WHERE `inspect_result` = '不合格') q
        ON q.`batch_id` = b.`batch_id`
       SET b.`batch_status` = '已封存'
     WHERE b.`batch_status` <> '已封存';
END$$

DELIMITER ;

/* ---------- 事件核对 ---------- */
SELECT `EVENT_NAME`   AS `事件名`,
       `STATUS`       AS `状态`,
       `INTERVAL_VALUE` AS `间隔值`,
       `INTERVAL_FIELD` AS `间隔单位`,
       `LAST_EXECUTED`  AS `上次执行`,
       `EVENT_COMMENT`  AS `说明`
  FROM `information_schema`.`EVENTS`
 WHERE `EVENT_SCHEMA` = 'agri_trace';
