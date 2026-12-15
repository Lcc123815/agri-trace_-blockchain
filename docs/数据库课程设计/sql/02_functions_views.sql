/* =============================================================================
   农产品溯源管理系统 —— 数据库脚本（第二部分：函数与视图）
   执行顺序：01_agri_trace_schema.sql → 本文件 → 03_triggers_procedures.sql → 04_seed_data.sql
   说明：函数用于把"批次质检结论""批次累计销量"封装成可复用逻辑，
        视图面向消费者溯源页与后台统计，避免应用层重复拼装多表连接。
   ============================================================================= */

USE `agri_trace`;

DROP FUNCTION IF EXISTS `fn_batch_quality`;
DROP FUNCTION IF EXISTS `fn_batch_sold_qty`;

DELIMITER $$

/* -----------------------------------------------------------------------------
   fn_batch_quality：根据质检明细汇总批次结论
   返回值：'未质检' / '合格' / '不合格'（只要有一项不合格，整批判为不合格）
   ----------------------------------------------------------------------------- */
CREATE FUNCTION `fn_batch_quality`(p_batch_id INT UNSIGNED)
RETURNS VARCHAR(10)
READS SQL DATA
BEGIN
    DECLARE v_total INT DEFAULT 0;
    DECLARE v_fail  INT DEFAULT 0;

    SELECT COUNT(*), COUNT(CASE WHEN inspect_result = '不合格' THEN 1 END)
      INTO v_total, v_fail
      FROM quality_inspection
     WHERE batch_id = p_batch_id;

    IF v_total = 0 THEN
        RETURN '未质检';
    ELSEIF v_fail > 0 THEN
        RETURN '不合格';
    ELSE
        RETURN '合格';
    END IF;
END$$

/* -----------------------------------------------------------------------------
   fn_batch_sold_qty：批次累计销售数量（kg）
   ----------------------------------------------------------------------------- */
CREATE FUNCTION `fn_batch_sold_qty`(p_batch_id INT UNSIGNED)
RETURNS DECIMAL(14,2)
READS SQL DATA
BEGIN
    RETURN (SELECT COALESCE(SUM(quantity), 0)
              FROM sales_record
             WHERE batch_id = p_batch_id);
END$$

DELIMITER ;

/* -----------------------------------------------------------------------------
   v_batch_overview：批次一屏概览
   用途：后台批次列表、消费者首页卡片
   ----------------------------------------------------------------------------- */
CREATE OR REPLACE VIEW `v_batch_overview` AS
SELECT
    b.`batch_id`,
    b.`batch_no`,
    b.`product_name`,
    b.`category`,
    pb.`base_code`,
    pb.`base_name`,
    pb.`address`                          AS `base_address`,
    b.`planting_start_date`,
    b.`expected_harvest_date`,
    b.`actual_harvest_date`,
    b.`planned_qty`,
    b.`actual_qty`,
    b.`batch_status`,
    (SELECT COUNT(*) FROM `planting_record` p  WHERE p.`batch_id` = b.`batch_id`) AS `planting_cnt`,
    (SELECT COUNT(*) FROM `processing_record` c WHERE c.`batch_id` = b.`batch_id`) AS `process_cnt`,
    (SELECT COUNT(DISTINCT q.`report_no`) FROM `quality_inspection` q WHERE q.`batch_id` = b.`batch_id`) AS `report_cnt`,
    (SELECT COUNT(*) FROM `quality_inspection` q WHERE q.`batch_id` = b.`batch_id` AND q.`inspect_result` = '不合格') AS `fail_item_cnt`,
    `fn_batch_quality`(b.`batch_id`)       AS `quality_conclusion`,
    `fn_batch_sold_qty`(b.`batch_id`)      AS `sold_qty`,
    ROUND(`fn_batch_sold_qty`(b.`batch_id`) / NULLIF(b.`actual_qty`, 0) * 100, 2) AS `sold_rate_pct`
FROM `product_batch` b
JOIN `production_base` pb ON pb.`base_id` = b.`base_id`;

/* -----------------------------------------------------------------------------
   v_batch_timeline：批次全链路时间轴
   用途：消费者扫码后按时间顺序展示"种植 → 加工 → 质检 → 销售"
   ----------------------------------------------------------------------------- */
CREATE OR REPLACE VIEW `v_batch_timeline` AS
SELECT
    b.`batch_no`,
    1                          AS `stage_order`,
    '种植'                     AS `stage`,
    p.`operation_date`         AS `happen_date`,
    p.`farm_type`              AS `item`,
    CONCAT('物料：', COALESCE(m.`material_name`, '无'),
           IF(p.`dosage` IS NULL, '', CONCAT('，用量：', p.`dosage`, COALESCE(m.`unit`, ''))),
           '；操作员：', p.`operator`) AS `detail`
FROM `planting_record` p
JOIN `product_batch` b ON b.`batch_id` = p.`batch_id`
LEFT JOIN `material` m ON m.`material_id` = p.`material_id`
UNION ALL
SELECT
    b.`batch_no`,
    2,
    '加工',
    DATE(c.`process_time`),
    c.`process_stage`,
    CONCAT(c.`factory_name`, '；负责人：', c.`manager`,
           IF(c.`input_qty` IS NULL, '', CONCAT('；投入/产出：', c.`input_qty`, '/', COALESCE(c.`output_qty`, 0), 'kg')))
FROM `processing_record` c
JOIN `product_batch` b ON b.`batch_id` = c.`batch_id`
UNION ALL
SELECT
    b.`batch_no`,
    3,
    '质检',
    q.`inspect_date`,
    q.`inspect_item`,
    CONCAT('检测值 ', q.`inspect_value`, '（标准 ', q.`standard_value`, '）→ ', q.`inspect_result`,
           '；', q.`agency`)
FROM `quality_inspection` q
JOIN `product_batch` b ON b.`batch_id` = q.`batch_id`
UNION ALL
SELECT
    b.`batch_no`,
    4,
    '销售',
    s.`sales_date`,
    cu.`customer_name`,
    CONCAT(s.`quantity`, 'kg × ', s.`unit_price`, '元/kg = ', s.`amount`, '元；渠道：', s.`channel`)
FROM `sales_record` s
JOIN `product_batch` b ON b.`batch_id` = s.`batch_id`
JOIN `customer` cu      ON cu.`customer_id` = s.`customer_id`;

/* -----------------------------------------------------------------------------
   v_base_output_stats：生产基地产量与合格率统计
   用途：后台"基地管理"看板
   ----------------------------------------------------------------------------- */
CREATE OR REPLACE VIEW `v_base_output_stats` AS
SELECT
    pb.`base_id`,
    pb.`base_code`,
    pb.`base_name`,
    pb.`area_mu`,
    COUNT(b.`batch_id`)                                        AS `batch_cnt`,
    SUM(b.`planned_qty`)                                       AS `planned_total`,
    SUM(COALESCE(b.`actual_qty`, 0))                            AS `actual_total`,
    ROUND(SUM(COALESCE(b.`actual_qty`, 0)) / NULLIF(SUM(b.`planned_qty`), 0) * 100, 2) AS `achieve_rate_pct`,
    COUNT(CASE WHEN `fn_batch_quality`(b.`batch_id`) = '合格'   THEN 1 END) AS `qualified_batch_cnt`,
    COUNT(CASE WHEN `fn_batch_quality`(b.`batch_id`) = '不合格' THEN 1 END) AS `failed_batch_cnt`
FROM `production_base` pb
LEFT JOIN `product_batch` b ON b.`base_id` = pb.`base_id`
GROUP BY pb.`base_id`, pb.`base_code`, pb.`base_name`, pb.`area_mu`;

/* -----------------------------------------------------------------------------
   v_quality_fail_list：不合格批次与流向清单（召回用）
   ----------------------------------------------------------------------------- */
CREATE OR REPLACE VIEW `v_quality_fail_list` AS
SELECT
    b.`batch_id`,
    b.`batch_no`,
    b.`product_name`,
    pb.`base_name`,
    q.`report_no`,
    q.`inspect_item`,
    q.`inspect_value`,
    q.`standard_value`,
    q.`inspect_date`,
    q.`agency`,
    b.`batch_status`,
    (SELECT GROUP_CONCAT(DISTINCT cu.`customer_name` ORDER BY cu.`customer_name` SEPARATOR '、')
       FROM `sales_record` s
       JOIN `customer` cu ON cu.`customer_id` = s.`customer_id`
      WHERE s.`batch_id` = b.`batch_id`) AS `sold_to`
FROM `quality_inspection` q
JOIN `product_batch` b   ON b.`batch_id` = q.`batch_id`
JOIN `production_base` pb ON pb.`base_id` = b.`base_id`
WHERE q.`inspect_result` = '不合格';

/* -----------------------------------------------------------------------------
   v_batch_trace_json：批次全链路 JSON（可直接对接前端 H5 溯源页）
   说明：对应现有后端 GET /api/trace/scan/{code} 的返回结构，
        利用 JSON 函数把四段链路一次性组装，减少前端多次请求。
   ----------------------------------------------------------------------------- */
CREATE OR REPLACE VIEW `v_batch_trace_json` AS
SELECT
    b.`batch_no`,
    JSON_OBJECT(
        'batch_no',  b.`batch_no`,
        'product',   b.`product_name`,
        'category',  b.`category`,
        'status',    b.`batch_status`,
        'quality',   `fn_batch_quality`(b.`batch_id`),
        'base', JSON_OBJECT(
            'code',    pb.`base_code`,
            'name',    pb.`base_name`,
            'address', pb.`address`,
            'contact', pb.`contact_person`
        ),
        'planting', (
            SELECT COALESCE(JSON_ARRAYAGG(JSON_OBJECT(
                       'date', p.`operation_date`, 'type', p.`farm_type`,
                       'material', m.`material_name`, 'dosage', p.`dosage`,
                       'unit', m.`unit`, 'operator', p.`operator`)), JSON_ARRAY())
              FROM `planting_record` p
              LEFT JOIN `material` m ON m.`material_id` = p.`material_id`
             WHERE p.`batch_id` = b.`batch_id`
        ),
        'processing', (
            SELECT COALESCE(JSON_ARRAYAGG(JSON_OBJECT(
                       'stage', c.`process_stage`, 'time', c.`process_time`,
                       'factory', c.`factory_name`, 'manager', c.`manager`,
                       'input_qty', c.`input_qty`, 'output_qty', c.`output_qty`)), JSON_ARRAY())
              FROM `processing_record` c
             WHERE c.`batch_id` = b.`batch_id`
        ),
        'inspection', (
            SELECT COALESCE(JSON_ARRAYAGG(JSON_OBJECT(
                       'report_no', q.`report_no`, 'item', q.`inspect_item`,
                       'value', q.`inspect_value`, 'standard', q.`standard_value`,
                       'result', q.`inspect_result`, 'agency', q.`agency`,
                       'inspector', q.`inspector`, 'date', q.`inspect_date`)), JSON_ARRAY())
              FROM `quality_inspection` q
             WHERE q.`batch_id` = b.`batch_id`
        ),
        'sales', (
            SELECT COALESCE(JSON_ARRAYAGG(JSON_OBJECT(
                       'date', s.`sales_date`, 'customer', cu.`customer_name`,
                       'quantity', s.`quantity`, 'amount', s.`amount`,
                       'channel', s.`channel`)), JSON_ARRAY())
              FROM `sales_record` s
              JOIN `customer` cu ON cu.`customer_id` = s.`customer_id`
             WHERE s.`batch_id` = b.`batch_id`
        )
    ) AS `trace_json`
FROM `product_batch` b
JOIN `production_base` pb ON pb.`base_id` = b.`base_id`;