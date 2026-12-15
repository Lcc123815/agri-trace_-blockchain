/* =============================================================================
   农产品溯源管理系统 —— 截图专用脚本（第八部分）
   用法：在 Navicat / DBeaver / MySQL 命令行里，从上到下逐块执行，
         每块执行完就截图保存为对应文件名（存到 docs/数据库课程设计/图/ 目录）。
   注意：本脚本不修改任何业务数据，唯一的写操作在“截图 6”会故意报错，
         在“截图 7”中被 ROLLBACK 回滚，跑完数据库与之前完全一致。
   ============================================================================= */

USE `agri_trace`;

/* =============================================================================
   截图 1 → 图 5-1  事件清单
   保存为：图/截图1_事件清单.png
   ============================================================================= */
SELECT `EVENT_NAME`     AS `事件名`,
       `STATUS`         AS `状态`,
       `INTERVAL_VALUE` AS `间隔值`,
       `INTERVAL_FIELD` AS `间隔单位`,
       `LAST_EXECUTED`  AS `上次执行`,
       `EVENT_COMMENT`  AS `说明`
  FROM `information_schema`.`EVENTS`
 WHERE `EVENT_SCHEMA` = 'agri_trace';

/* 可选：再截一张调度器开关（显示 ON） */
SELECT @@event_scheduler AS `事件调度器`;


/* =============================================================================
   截图 2 → 图 5-2  各表记录数（每表 ≥50 条）
   保存为：图/截图2_各表行数.png
   ============================================================================= */
SELECT '生产基地' AS `数据表`, COUNT(*) AS `记录数` FROM `production_base`
UNION ALL SELECT '农资物料', COUNT(*) FROM `material`
UNION ALL SELECT '客户',     COUNT(*) FROM `customer`
UNION ALL SELECT '产品批次', COUNT(*) FROM `product_batch`
UNION ALL SELECT '种植记录', COUNT(*) FROM `planting_record`
UNION ALL SELECT '加工记录', COUNT(*) FROM `processing_record`
UNION ALL SELECT '质检明细', COUNT(*) FROM `quality_inspection`
UNION ALL SELECT '销售记录', COUNT(*) FROM `sales_record`
UNION ALL SELECT '存证区块', COUNT(*) FROM `trace_block`
UNION ALL SELECT '系统用户', COUNT(*) FROM `users`;


/* =============================================================================
   截图 3 → 图 5-3  查询 1：批次 1 的全链路时间轴（应 15 行）
   保存为：图/截图3_查询1时间轴.png
   ============================================================================= */
SELECT `stage`       AS `环节`,
       `happen_date` AS `发生日期`,
       `item`        AS `事项`,
       `detail`      AS `详情`
  FROM `v_batch_timeline`
 WHERE `batch_no` = 'B20260301-SD-0001-01'
 ORDER BY `happen_date`, `stage_order`;


/* =============================================================================
   截图 4 → 图 5-4  查询 4：安全间隔期风险批次（应 2 行“风险：间隔不足”）
   保存为：图/截图4_查询4风险.png
   提示：结果按“判定”倒序，风险两行在最前面，直接截表格前几行即可。
   ============================================================================= */
SELECT b.`batch_no`,
       b.`product_name`,
       m.`material_name`           AS `农药名称`,
       p.`operation_date`          AS `施药日期`,
       m.`safety_interval_days`    AS `安全间隔期(天)`,
       COALESCE(b.`actual_harvest_date`, b.`expected_harvest_date`) AS `采收日期`,
       DATEDIFF(COALESCE(b.`actual_harvest_date`, b.`expected_harvest_date`), p.`operation_date`) AS `实际间隔(天)`,
       CASE WHEN DATEDIFF(COALESCE(b.`actual_harvest_date`, b.`expected_harvest_date`), p.`operation_date`)
                 < m.`safety_interval_days`
            THEN '风险：间隔不足' ELSE '合规' END AS `判定`
  FROM `planting_record` p
  JOIN `product_batch` b ON b.`batch_id`    = p.`batch_id`
  JOIN `material` m      ON m.`material_id` = p.`material_id`
 WHERE m.`material_type` = '农药'
 ORDER BY `判定` DESC, b.`batch_no`;


/* =============================================================================
   截图 5 → 图 5-5  查询 10：不合格批次召回清单（应 3 行，均已封存、未出库）
   保存为：图/截图5_查询10召回.png
   ============================================================================= */
SELECT `batch_no`, `product_name`, `base_name`, `inspect_item`,
       `inspect_value`, `standard_value`, `batch_status`,
       COALESCE(`sold_to`, '未出库') AS `已售客户`
  FROM `v_quality_fail_list`
 ORDER BY `batch_no`;


/* =============================================================================
   截图 6 → 图 5-6  触发器拦截：向“已封存”批次插销售记录（会报错）
   保存为：图/截图6_触发器拦截.png
   预期报错：ERROR 1644 (45000): 销售失败：批次已封存（质检不合格或被召回）
   说明：B20260305-SD-0001-02 质检不合格已被触发器封存，此处故意插入一笔销量。
   ============================================================================= */
INSERT INTO `sales_record`
    (`batch_id`, `customer_id`, `sales_date`, `quantity`, `unit_price`, `channel`, `invoice_no`, `operator`)
VALUES
    (2, 8, '2026-07-01', 100.00, 5.20, '批发', 'XS-SHOT-0001', '赵六');


/* =============================================================================
   截图 7 → 图 5-7  事务回滚：建批 + 农事记录同生共死
   保存为：图/截图7_事务回滚.png
   执行顺序：START TRANSACTION → 建批 → 查批次数 → 插农事 → 查农事数 → ROLLBACK → 再查批次数
   预期：事务内批次数 61、农事 1 条；ROLLBACK 后批次数回到 60。
   ============================================================================= */
START TRANSACTION;

CALL `sp_create_batch`('HN-0002', '樱桃番茄', '蔬菜', '2026-08-01', '2026-11-10', 6000.00, @shot_batch_no);

SELECT @shot_batch_no AS `事务内新批次号`,
       (SELECT COUNT(*) FROM `product_batch`) AS `事务内批次数`;

INSERT INTO `planting_record`
    (`batch_id`, `farm_type`, `operation_date`, `material_id`, `dosage`, `operator`, `weather`, `remark`)
SELECT `batch_id`, '整地', '2026-08-01', NULL, NULL, '王建国', '晴', '截图演示：整地'
  FROM `product_batch` WHERE `batch_no` = @shot_batch_no;

SELECT COUNT(*) AS `事务内农事记录数`
  FROM `planting_record` p
  JOIN `product_batch` b ON b.`batch_id` = p.`batch_id`
 WHERE b.`batch_no` = @shot_batch_no;

ROLLBACK;

SELECT COUNT(*) AS `批次数（回滚后）` FROM `product_batch`;
