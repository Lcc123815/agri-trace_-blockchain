/* =============================================================================
   农产品溯源管理系统 —— 数据库脚本（第五部分：典型查询与业务验证）
   用途：
     ① 验证设计是否支撑"消费者按批次号溯源"这一核心功能；
     ② 验证范式拆分后多表连接的可读性与性能；
     ③ 验证触发器、存储过程、生成列、窗口函数等对象确实生效。
   ============================================================================= */

USE `agri_trace`;

/* -----------------------------------------------------------------------------
   查询 1：消费者扫码溯源 —— 输入批次号，按时间顺序输出全链路时间轴
   ----------------------------------------------------------------------------- */
SELECT `stage`        AS `环节`,
       `happen_date`  AS `发生日期`,
       `item`         AS `事项`,
       `detail`       AS `详情`
  FROM `v_batch_timeline`
 WHERE `batch_no` = 'B20260301-SD-0001-01'
 ORDER BY `happen_date`, `stage_order`;

/* -----------------------------------------------------------------------------
   查询 2：一次查询拿到完整 JSON（供 H5 溯源页 / 开放接口直接返回）
   ----------------------------------------------------------------------------- */
SELECT `batch_no`, `trace_json`
  FROM `v_batch_trace_json`
 WHERE `batch_no` = 'B20260301-SD-0001-01';

/* -----------------------------------------------------------------------------
   查询 3：批次一屏概览（后台列表页）
   ----------------------------------------------------------------------------- */
SELECT `batch_no`, `product_name`, `base_name`, `batch_status`,
       `planting_cnt` AS `种植记录数`, `process_cnt` AS `加工环节数`,
       `quality_conclusion` AS `质检结论`,
       CONCAT(`sold_qty`, '/', COALESCE(`actual_qty`, 0), ' kg') AS `销售进度`,
       `sold_rate_pct` AS `售出率%`
  FROM `v_batch_overview`
 ORDER BY `batch_id`;

/* -----------------------------------------------------------------------------
   查询 4：安全间隔期核查 —— 找出"施药日期距采收不足安全间隔期"的风险批次
   业务价值：这是农残超标最常见的原因，可在采收前预警，而不是等质检不合格
   ----------------------------------------------------------------------------- */
SELECT b.`batch_no`,
       b.`product_name`,
       m.`material_name`                        AS `农药名称`,
       p.`operation_date`                       AS `施药日期`,
       m.`safety_interval_days`                 AS `安全间隔期(天)`,
       COALESCE(b.`actual_harvest_date`, b.`expected_harvest_date`) AS `采收日期`,
       DATEDIFF(COALESCE(b.`actual_harvest_date`, b.`expected_harvest_date`), p.`operation_date`) AS `实际间隔(天)`,
       CASE
           WHEN DATEDIFF(COALESCE(b.`actual_harvest_date`, b.`expected_harvest_date`), p.`operation_date`)
                < m.`safety_interval_days` THEN '风险：间隔不足'
           ELSE '合规'
       END                                      AS `判定`
  FROM `planting_record` p
  JOIN `product_batch` b ON b.`batch_id`     = p.`batch_id`
  JOIN `material` m      ON m.`material_id`  = p.`material_id`
 WHERE m.`material_type` = '农药'
 ORDER BY `判定` DESC, b.`batch_no`;

/* -----------------------------------------------------------------------------
   查询 5：加工综合损耗率（首环节投入 vs 末环节产出，窗口函数实现）
   ----------------------------------------------------------------------------- */
WITH `proc` AS (
    SELECT b.`batch_no`,
           c.`input_qty`, c.`output_qty`,
           FIRST_VALUE(c.`input_qty`)  OVER (PARTITION BY b.`batch_id` ORDER BY c.`process_time`)               AS `first_in`,
           FIRST_VALUE(c.`output_qty`) OVER (PARTITION BY b.`batch_id` ORDER BY c.`process_time` DESC ROWS UNBOUNDED PRECEDING) AS `last_out`
      FROM `processing_record` c
      JOIN `product_batch` b ON b.`batch_id` = c.`batch_id`
)
SELECT `batch_no`,
       MAX(`first_in`)  AS `投入量(kg)`,
       MAX(`last_out`)  AS `成品量(kg)`,
       ROUND((MAX(`first_in`) - MAX(`last_out`)) / NULLIF(MAX(`first_in`), 0) * 100, 2) AS `综合损耗率%`
  FROM `proc`
 GROUP BY `batch_no`
 ORDER BY `综合损耗率%` DESC;

/* -----------------------------------------------------------------------------
   查询 6：客户贡献排名（窗口函数 RANK）
   ----------------------------------------------------------------------------- */
SELECT cu.`customer_name`, cu.`customer_type`,
       COUNT(*)        AS `订单数`,
       SUM(s.`amount`) AS `销售额(元)`,
       RANK() OVER (ORDER BY SUM(s.`amount`) DESC) AS `销售额排名`
  FROM `sales_record` s
  JOIN `customer` cu ON cu.`customer_id` = s.`customer_id`
 GROUP BY cu.`customer_id`, cu.`customer_name`, cu.`customer_type`;

/* -----------------------------------------------------------------------------
   查询 7：月度质检项合格率
   ----------------------------------------------------------------------------- */
SELECT DATE_FORMAT(`inspect_date`, '%Y-%m') AS `月份`,
       COUNT(DISTINCT `report_no`)           AS `报告份数`,
       COUNT(*)                              AS `检测项数`,
       COUNT(CASE WHEN `inspect_result` = '合格' THEN 1 END) AS `合格项数`,
       ROUND(COUNT(CASE WHEN `inspect_result` = '合格' THEN 1 END) / COUNT(*) * 100, 2) AS `项合格率%`
  FROM `quality_inspection`
 GROUP BY DATE_FORMAT(`inspect_date`, '%Y-%m')
 ORDER BY `月份`;

/* -----------------------------------------------------------------------------
   查询 8：基地产量与合格率（后台看板）
   ----------------------------------------------------------------------------- */
SELECT `base_code`, `base_name`, `area_mu`, `batch_cnt`,
       `planned_total`, `actual_total`, `achieve_rate_pct`,
       `qualified_batch_cnt`, `failed_batch_cnt`
  FROM `v_base_output_stats`
 ORDER BY `actual_total` DESC;

/* -----------------------------------------------------------------------------
   查询 9：数据一致性巡检
     9-1 已发生销售但没有任何质检记录（理论上被触发器拦截，用于巡检历史脏数据）
     9-2 已采收却没有加工记录的批次（链路断点）
     9-3 超过预计收获日期 30 天仍停留在"种植中"的异常批次
   ----------------------------------------------------------------------------- */
SELECT b.`batch_no`, b.`batch_status`
  FROM `product_batch` b
 WHERE EXISTS (SELECT 1 FROM `sales_record` s WHERE s.`batch_id` = b.`batch_id`)
   AND NOT EXISTS (SELECT 1 FROM `quality_inspection` q WHERE q.`batch_id` = b.`batch_id`);

SELECT b.`batch_no`, b.`batch_status`, b.`actual_harvest_date`
  FROM `product_batch` b
 WHERE b.`actual_harvest_date` IS NOT NULL
   AND NOT EXISTS (SELECT 1 FROM `processing_record` c WHERE c.`batch_id` = b.`batch_id`);

SELECT b.`batch_no`, b.`expected_harvest_date`, DATEDIFF(CURDATE(), b.`expected_harvest_date`) AS `逾期天数`
  FROM `product_batch` b
 WHERE b.`batch_status` = '种植中'
   AND b.`expected_harvest_date` < DATE_SUB(CURDATE(), INTERVAL 30 DAY);

/* -----------------------------------------------------------------------------
   查询 10：不合格批次与流向（召回清单）
   ----------------------------------------------------------------------------- */
SELECT `batch_no`, `product_name`, `base_name`, `inspect_item`,
       `inspect_value`, `standard_value`, `batch_status`, COALESCE(`sold_to`, '未出库') AS `已售客户`
  FROM `v_quality_fail_list`
 ORDER BY `batch_no`;

/* -----------------------------------------------------------------------------
   调用 11：存储过程 —— 一批次一查询
   ----------------------------------------------------------------------------- */
CALL `sp_trace_batch`('B20260301-SD-0001-01');

/* -----------------------------------------------------------------------------
   调用 12：存储过程 —— 自动生成批次号建批（OUT 参数返回新批次号）
   -----------------------------------------------------------------------------
   说明：以下 12、13 两条演示都在事务中执行并统一 ROLLBACK，目的是让评阅者看到
        "建批 → 登记农事" 的原子性，同时不污染示例数据（执行后批次数仍为 60）。
   ----------------------------------------------------------------------------- */
START TRANSACTION;

SET @new_batch_no = '';
CALL `sp_create_batch`('HN-0002', '樱桃番茄', '蔬菜', '2026-08-01', '2026-11-10', 6000.00, @new_batch_no);
SELECT @new_batch_no AS `新批次号`;

/* -----------------------------------------------------------------------------
   调用 13：事务控制示例 —— 建批 + 首条农事记录必须同生共死
   ----------------------------------------------------------------------------- */
    SET @tx_batch_no = '';
    CALL `sp_create_batch`('SN-0003', '秦冠苹果', '水果', '2026-09-01', '2027-10-15', 12000.00, @tx_batch_no);
    INSERT INTO `planting_record` (`batch_id`, `farm_type`, `operation_date`, `operator`, `remark`)
    SELECT `batch_id`, '整地', '2026-09-01', '张长福', '新建批次同时登记整地'
      FROM `product_batch` WHERE `batch_no` = @tx_batch_no;
    SELECT @tx_batch_no AS `事务内批次号`,
           (SELECT COUNT(*) FROM `planting_record` WHERE `batch_id` =
              (SELECT `batch_id` FROM `product_batch` WHERE `batch_no` = @tx_batch_no)) AS `事务内农事记录数`;

ROLLBACK;

/* 回滚后核对：批次数与演示前一致 */
SELECT COUNT(*) AS `批次数（回滚后）` FROM `product_batch`;

/* -----------------------------------------------------------------------------
   验证 14：触发器拦截效果（取消注释后逐条执行，可看到数据库主动报错）
   -----------------------------------------------------------------------------
   -- ① 销售已封存批次 → ERROR 1644: 销售失败：批次已封存（质检不合格或被召回）
   INSERT INTO `sales_record` (`batch_id`, `customer_id`, `sales_date`, `quantity`, `unit_price`, `channel`, `invoice_no`, `operator`)
   VALUES (2, 1, '2026-06-12', 100.00, 5.00, '批发', 'XS-TEST-001', '赵六');

   -- ② 超量销售 → ERROR 1644: 销售失败：累计销量已超过该批次实际产量
   INSERT INTO `sales_record` (`batch_id`, `customer_id`, `sales_date`, `quantity`, `unit_price`, `channel`, `invoice_no`, `operator`)
   VALUES (1, 2, '2026-06-26', 500.00, 7.00, '批发', 'XS-TEST-002', '赵六');

   -- ③ 销售不存在的批次 → ERROR 1644: 销售失败：批次不存在（触发器前置校验，早于外键）
   INSERT INTO `sales_record` (`batch_id`, `customer_id`, `sales_date`, `quantity`, `unit_price`, `operator`)
   VALUES (999, 1, '2026-06-26', 10.00, 5.00, '赵六');

   -- ④ 收获日期早于种植日期 → ERROR 3819: 违反检查约束 ck_batch_date
   UPDATE `product_batch` SET `expected_harvest_date` = '2026-02-01' WHERE `batch_id` = 4;

   -- ⑤ 查看链式存证
   SELECT `block_index`, `stage_type`, LEFT(`data_hash`, 16) AS `hash前16位`, `created_at`
     FROM `trace_block` ORDER BY `block_index`;
   ----------------------------------------------------------------------------- */