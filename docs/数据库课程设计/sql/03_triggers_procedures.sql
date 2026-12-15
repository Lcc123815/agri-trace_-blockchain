/* =============================================================================
   农产品溯源管理系统 —— 数据库脚本（第三部分：触发器与存储过程）
   业务规则落库：把"不能卖不合格批次""不能超卖""批次号自动生成""一键溯源"
                这类强规则交给数据库执行，应用层即使有 bug 也不会写进脏数据。
   ============================================================================= */

USE `agri_trace`;

DROP TRIGGER IF EXISTS `trg_sales_before_insert`;
DROP TRIGGER IF EXISTS `trg_sales_after_insert`;
DROP TRIGGER IF EXISTS `trg_qi_after_insert`;
DROP PROCEDURE IF EXISTS `sp_create_batch`;
DROP PROCEDURE IF EXISTS `sp_trace_batch`;
DROP PROCEDURE IF EXISTS `sp_append_block`;

DELIMITER $$

/* -----------------------------------------------------------------------------
   T1. 销售出库前校验（BEFORE INSERT）
       规则：① 批次必须存在且未封存；② 质检不合格禁止出库；③ 累计销量不得超过实际产量
   ----------------------------------------------------------------------------- */
CREATE TRIGGER `trg_sales_before_insert`
BEFORE INSERT ON `sales_record`
FOR EACH ROW
BEGIN
    DECLARE v_status   VARCHAR(10);
    DECLARE v_actual   DECIMAL(12,2);
    DECLARE v_sold     DECIMAL(14,2);
    DECLARE v_quality  VARCHAR(10);

    SELECT `batch_status`, `actual_qty`
      INTO v_status, v_actual
      FROM `product_batch`
     WHERE `batch_id` = NEW.`batch_id`;

    IF v_status IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '销售失败：批次不存在';
    END IF;

    IF v_status = '已封存' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '销售失败：批次已封存（质检不合格或被召回）';
    END IF;

    SET v_quality = `fn_batch_quality`(NEW.`batch_id`);
    IF v_quality = '不合格' THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '销售失败：该批次存在不合格检测项，禁止出库';
    END IF;

    SELECT COALESCE(SUM(`quantity`), 0)
      INTO v_sold
      FROM `sales_record`
     WHERE `batch_id` = NEW.`batch_id`;

    IF v_actual IS NOT NULL AND v_sold + NEW.`quantity` > v_actual THEN
        SIGNAL SQLSTATE '45000'
            SET MESSAGE_TEXT = '销售失败：累计销量已超过该批次实际产量';
    END IF;
END$$

/* -----------------------------------------------------------------------------
   T2. 销售完成后自动结批（AFTER INSERT）：售完自动置为"已售罄"
   ----------------------------------------------------------------------------- */
CREATE TRIGGER `trg_sales_after_insert`
AFTER INSERT ON `sales_record`
FOR EACH ROW
BEGIN
    DECLARE v_actual DECIMAL(12,2);
    DECLARE v_sold   DECIMAL(14,2);

    SELECT `actual_qty` INTO v_actual FROM `product_batch` WHERE `batch_id` = NEW.`batch_id`;
    SELECT COALESCE(SUM(`quantity`), 0) INTO v_sold
      FROM `sales_record` WHERE `batch_id` = NEW.`batch_id`;

    IF v_actual IS NOT NULL AND v_sold >= v_actual THEN
        UPDATE `product_batch`
           SET `batch_status` = '已售罄'
         WHERE `batch_id` = NEW.`batch_id`
           AND `batch_status` <> '已封存';
    END IF;
END$$

/* -----------------------------------------------------------------------------
   T3. 质检结果联动批次状态（AFTER INSERT）
       不合格 → 立即封存；合格且处于"待质检" → 允许入库
   ----------------------------------------------------------------------------- */
CREATE TRIGGER `trg_qi_after_insert`
AFTER INSERT ON `quality_inspection`
FOR EACH ROW
BEGIN
    IF NEW.`inspect_result` = '不合格' THEN
        UPDATE `product_batch`
           SET `batch_status` = '已封存'
         WHERE `batch_id` = NEW.`batch_id`
           AND `batch_status` <> '已售罄';
    ELSE
        UPDATE `product_batch`
           SET `batch_status` = '已入库'
         WHERE `batch_id` = NEW.`batch_id`
           AND `batch_status` = '待质检';
    END IF;
END$$

/* -----------------------------------------------------------------------------
   P1. sp_create_batch：按"B + 种植日期 + 基地编码 + 流水号"生成批次号并建档
       OUT 参数返回新批次号，供应用层生成二维码
   ----------------------------------------------------------------------------- */
CREATE PROCEDURE `sp_create_batch`(
    IN  p_base_code        CHAR(10),
    IN  p_product_name     VARCHAR(100),
    IN  p_category         VARCHAR(32),
    IN  p_plant_start      DATE,
    IN  p_expected_harvest DATE,
    IN  p_planned_qty      DECIMAL(12,2),
    OUT p_batch_no         VARCHAR(32)
)
BEGIN
    DECLARE v_base_id INT UNSIGNED;
    DECLARE v_prefix  VARCHAR(32);
    DECLARE v_seq     INT DEFAULT 1;

    DECLARE EXIT HANDLER FOR SQLEXCEPTION
    BEGIN
        ROLLBACK;
        RESIGNAL;
    END;

    SELECT `base_id` INTO v_base_id FROM `production_base` WHERE `base_code` = p_base_code;
    IF v_base_id IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '建批失败：基地编码不存在';
    END IF;

    IF p_expected_harvest < p_plant_start THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '建批失败：预计收获日期不能早于种植日期';
    END IF;

    SET v_prefix = CONCAT('B', DATE_FORMAT(p_plant_start, '%Y%m%d'), '-', p_base_code, '-');

    /* 说明：存储过程内部不自行 COMMIT，事务边界交给调用方控制，
       这样"建批 + 登记首条农事"才能在一个事务里同生共死（见 05 号脚本的事务示例）。 */
    SELECT COUNT(*) + 1 INTO v_seq
      FROM `product_batch`
     WHERE `batch_no` LIKE CONCAT(v_prefix, '%');

    SET p_batch_no = CONCAT(v_prefix, LPAD(v_seq, 2, '0'));

    INSERT INTO `product_batch`
        (`batch_no`, `product_name`, `category`, `base_id`,
         `planting_start_date`, `expected_harvest_date`, `planned_qty`, `batch_status`)
    VALUES
        (p_batch_no, p_product_name, p_category, v_base_id,
         p_plant_start, p_expected_harvest, p_planned_qty, '种植中');
END$$

/* -----------------------------------------------------------------------------
   P2. sp_trace_batch：消费者"一批次一查询"全链路溯源（返回 5 个结果集）
       应用层只需传批次号，即可拿到基地、种植、加工、质检、销售五段数据
   ----------------------------------------------------------------------------- */
CREATE PROCEDURE `sp_trace_batch`(IN p_batch_no VARCHAR(32))
BEGIN
    -- ① 批次与基地
    SELECT b.`batch_no`, b.`product_name`, b.`category`, b.`batch_status`,
           b.`planting_start_date`, b.`expected_harvest_date`, b.`actual_harvest_date`,
           b.`planned_qty`, b.`actual_qty`,
           pb.`base_name`, pb.`address`, pb.`contact_person`, pb.`contact_phone`,
           `fn_batch_quality`(b.`batch_id`) AS `quality_conclusion`
      FROM `product_batch` b
      JOIN `production_base` pb ON pb.`base_id` = b.`base_id`
     WHERE b.`batch_no` = p_batch_no;

    -- ② 种植记录
    SELECT p.`operation_date`, p.`farm_type`, m.`material_name`, m.`material_type`,
           p.`dosage`, m.`unit`, p.`operator`, p.`weather`, p.`remark`
      FROM `planting_record` p
      JOIN `product_batch` b ON b.`batch_id` = p.`batch_id`
      LEFT JOIN `material` m ON m.`material_id` = p.`material_id`
     WHERE b.`batch_no` = p_batch_no
     ORDER BY p.`operation_date`;

    -- ③ 加工记录
    SELECT c.`process_stage`, c.`process_time`, c.`factory_name`,
           c.`input_qty`, c.`output_qty`,
           ROUND((c.`input_qty` - c.`output_qty`) / NULLIF(c.`input_qty`, 0) * 100, 2) AS `loss_rate_pct`,
           c.`manager`
      FROM `processing_record` c
      JOIN `product_batch` b ON b.`batch_id` = c.`batch_id`
     WHERE b.`batch_no` = p_batch_no
     ORDER BY c.`process_time`;

    -- ④ 质检报告
    SELECT q.`report_no`, q.`inspect_item`, q.`inspect_value`, q.`standard_value`,
           q.`inspect_result`, q.`agency`, q.`inspector`, q.`inspect_date`
      FROM `quality_inspection` q
      JOIN `product_batch` b ON b.`batch_id` = q.`batch_id`
     WHERE b.`batch_no` = p_batch_no
     ORDER BY q.`report_no`, q.`report_id`;

    -- ⑤ 销售流向
    SELECT s.`sales_date`, cu.`customer_name`, cu.`customer_type`,
           s.`quantity`, s.`unit_price`, s.`amount`, s.`channel`
      FROM `sales_record` s
      JOIN `product_batch` b ON b.`batch_id` = s.`batch_id`
      JOIN `customer` cu     ON cu.`customer_id` = s.`customer_id`
     WHERE b.`batch_no` = p_batch_no
     ORDER BY s.`sales_date`;
END$$

/* -----------------------------------------------------------------------------
   P3. sp_append_block：追加一条链式存证（计算 SHA-256 并与前块哈希串联）
       说明：课程设计中的"区块链"为链式哈希存证，用于防篡改演示；
            真实联盟链可在此基础上替换为链节点 SDK。
   ----------------------------------------------------------------------------- */
CREATE PROCEDURE `sp_append_block`(
    IN p_batch_no  VARCHAR(32),
    IN p_stage     VARCHAR(10),
    IN p_data      JSON
)
BEGIN
    DECLARE v_batch_id INT UNSIGNED;
    DECLARE v_idx      BIGINT UNSIGNED DEFAULT 0;
    DECLARE v_prev     CHAR(64) DEFAULT REPEAT('0', 64);

    SELECT `batch_id` INTO v_batch_id FROM `product_batch` WHERE `batch_no` = p_batch_no;
    IF v_batch_id IS NULL THEN
        SIGNAL SQLSTATE '45000' SET MESSAGE_TEXT = '上链失败：批次不存在';
    END IF;

    SELECT `block_index`, `data_hash`
      INTO v_idx, v_prev
      FROM `trace_block`
     ORDER BY `block_index` DESC
     LIMIT 1;

    IF v_idx IS NULL THEN
        SET v_idx  = 0;
        SET v_prev = REPEAT('0', 64);
    END IF;

    SET v_idx = v_idx + 1;

    INSERT INTO `trace_block`
        (`block_index`, `batch_id`, `stage_type`, `data_json`, `prev_hash`, `data_hash`)
    VALUES
        (v_idx, v_batch_id, p_stage, p_data, v_prev,
         SHA2(CONCAT(v_idx, v_prev, CAST(p_data AS CHAR)), 256));
END$$

DELIMITER ;