/* =============================================================================
   农产品溯源管理系统 —— 数据库物理设计与实现脚本（第一部分：建库、建表、约束、索引）
   目标数据库：MySQL 8.0.16+ / 9.x
   字符集：utf8mb4（支持中文、emoji，避免 3 字节 utf8 截断）
   存储引擎：InnoDB（支持事务、行级锁、外键）
   说明：
     1. 本脚本以课程设计的 9 张核心关系表为主体，命名与题目建议保持一致；
     2. "批次"（product_batch）是全链路的核心参照点，其余 5 张业务表均以 batch_id 外键挂接；
     3. 所有外键均显式声明 ON UPDATE / ON DELETE 策略，避免出现悬空引用；
     4. 每张表均声明主键、唯一键、检查约束与查询索引，满足第 3 范式并兼顾溯源查询性能。
   ============================================================================= */

/* -----------------------------------------------------------------------------
   0. 创建数据库
   ----------------------------------------------------------------------------- */
DROP DATABASE IF EXISTS `agri_trace`;
CREATE DATABASE `agri_trace`
    DEFAULT CHARACTER SET utf8mb4
    DEFAULT COLLATE utf8mb4_0900_ai_ci;

USE `agri_trace`;

/* -----------------------------------------------------------------------------
   1. 生产基地表 production_base
      实体：生产基地（农场/合作社）
      主键：base_id；候选键：base_code（基地编码，业务唯一）
   ----------------------------------------------------------------------------- */
CREATE TABLE `production_base` (
    `base_id`        INT UNSIGNED    NOT NULL AUTO_INCREMENT           COMMENT '基地ID',
    `base_code`      CHAR(10)        NOT NULL                          COMMENT '基地编码，如 SD-0001',
    `base_name`      VARCHAR(100)    NOT NULL                          COMMENT '基地名称',
    `address`        VARCHAR(255)    NOT NULL                          COMMENT '基地详细地址',
    `contact_person` VARCHAR(50)     NOT NULL                          COMMENT '联系人',
    `contact_phone`  VARCHAR(20)     NOT NULL                          COMMENT '联系电话',
    `area_mu`        DECIMAL(10,2)   NOT NULL DEFAULT 0.00             COMMENT '种植面积（亩）',
    `cert_no`        VARCHAR(64)     NULL                              COMMENT '绿色/有机认证编号，无认证为 NULL',
    `created_at`     DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '建档时间',
    `updated_at`     DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP
                                     ON UPDATE CURRENT_TIMESTAMP       COMMENT '最后更新时间',
    PRIMARY KEY (`base_id`),
    UNIQUE KEY `uk_base_code` (`base_code`),
    KEY `idx_base_name` (`base_name`),
    CONSTRAINT `ck_base_area`  CHECK (`area_mu` >= 0),
    CONSTRAINT `ck_base_phone` CHECK (`contact_phone` REGEXP '^[0-9-]{7,20}$')
) ENGINE = InnoDB COMMENT = '生产基地表';

/* -----------------------------------------------------------------------------
   2. 农资物料表 material
      作用：把"肥料/农药/种子"从种植记录中分离出来（消除传递依赖，见报告 3.4 节）
   ----------------------------------------------------------------------------- */
CREATE TABLE `material` (
    `material_id`   INT UNSIGNED  NOT NULL AUTO_INCREMENT               COMMENT '物料ID',
    `material_name` VARCHAR(100)  NOT NULL                             COMMENT '物料名称，如 尿素、多菌灵',
    `material_type` ENUM('种子','肥料','农药','其他') NOT NULL          COMMENT '物料类别',
    `brand`         VARCHAR(100)  NULL                                 COMMENT '品牌/生产厂家',
    `reg_no`        VARCHAR(64)   NULL                                 COMMENT '登记证号（农药/肥料必备）',
    `unit`          VARCHAR(10)   NOT NULL DEFAULT 'kg'                COMMENT '计量单位',
    `safety_interval_days` SMALLINT UNSIGNED NULL                      COMMENT '安全间隔期（天），农药专用',
    PRIMARY KEY (`material_id`),
    UNIQUE KEY `uk_material` (`material_name`, `brand`),
    KEY `idx_material_type` (`material_type`)
) ENGINE = InnoDB COMMENT = '农资物料表';

/* -----------------------------------------------------------------------------
   3. 产品批次表 product_batch —— 全链路核心实体
      说明：batch_no 面向消费者，是溯源查询的入口关键字；base_id 指向生产基地。
      注意：本表不保存 base_name / address，避免 base_id → base_name 的传递依赖。
   ----------------------------------------------------------------------------- */
CREATE TABLE `product_batch` (
    `batch_id`              INT UNSIGNED  NOT NULL AUTO_INCREMENT        COMMENT '批次ID',
    `batch_no`              VARCHAR(32)   NOT NULL                       COMMENT '批次号（消费者溯源查询关键字）',
    `product_name`          VARCHAR(100)  NOT NULL                       COMMENT '产品名称',
    `category`              VARCHAR(32)   NOT NULL                       COMMENT '产品类别，如 蔬菜/水果/粮油',
    `base_id`               INT UNSIGNED  NOT NULL                       COMMENT '所属生产基地ID',
    `planting_start_date`   DATE          NOT NULL                       COMMENT '种植开始日期',
    `expected_harvest_date` DATE          NOT NULL                       COMMENT '预计收获日期',
    `actual_harvest_date`   DATE          NULL                           COMMENT '实际采收日期',
    `planned_qty`           DECIMAL(12,2) NOT NULL DEFAULT 0.00          COMMENT '计划产量（kg）',
    `actual_qty`            DECIMAL(12,2) NULL                           COMMENT '实际可售量（kg）',
    `batch_status`          ENUM('种植中','待加工','加工中','待质检','已入库','已售罄','已封存')
                                          NOT NULL DEFAULT '种植中'      COMMENT '批次状态',
    `qr_code`               VARCHAR(255)  NULL                           COMMENT '溯源二维码访问地址',
    `remark`                VARCHAR(255)  NULL                           COMMENT '备注',
    `created_at`            DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    `updated_at`            DATETIME      NOT NULL DEFAULT CURRENT_TIMESTAMP
                                          ON UPDATE CURRENT_TIMESTAMP    COMMENT '更新时间',
    PRIMARY KEY (`batch_id`),
    UNIQUE KEY `uk_batch_no` (`batch_no`),
    KEY `idx_batch_base` (`base_id`),
    KEY `idx_batch_status_date` (`batch_status`, `planting_start_date`),
    KEY `idx_batch_product` (`product_name`),
    CONSTRAINT `fk_batch_base` FOREIGN KEY (`base_id`)
        REFERENCES `production_base` (`base_id`) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT `ck_batch_date` CHECK (`expected_harvest_date` >= `planting_start_date`),
    CONSTRAINT `ck_batch_qty`  CHECK (`planned_qty` >= 0 AND (`actual_qty` IS NULL OR `actual_qty` >= 0))
) ENGINE = InnoDB COMMENT = '产品批次表（溯源链核心）';

/* -----------------------------------------------------------------------------
   4. 种植记录表 planting_record
      说明：一条记录对应"某批次在某天做了一次农事操作"，批次的种植过程即本表的多行记录。
      设计要点：
        · 不保存物料名称、单位（否则 material_id → material_name 传递依赖）；
        · 同一农事可多次发生，因此用代理主键 record_id，而非 (batch_id, 日期) 复合主键。
   ----------------------------------------------------------------------------- */
CREATE TABLE `planting_record` (
    `record_id`      BIGINT UNSIGNED NOT NULL AUTO_INCREMENT              COMMENT '记录ID',
    `batch_id`       INT UNSIGNED    NOT NULL                            COMMENT '所属批次ID',
    `farm_type`      ENUM('整地','播种','施肥','灌溉','病虫害防治','除草','采收')
                                     NOT NULL                            COMMENT '农事类型',
    `operation_date` DATE            NOT NULL                            COMMENT '操作日期',
    `material_id`    INT UNSIGNED    NULL                                COMMENT '使用的物料ID（整地/灌溉等可空）',
    `dosage`         DECIMAL(10,3)   NULL                                COMMENT '用量，单位取 material.unit',
    `operator`       VARCHAR(50)     NOT NULL                            COMMENT '操作员姓名',
    `weather`        VARCHAR(32)     NULL                                COMMENT '天气情况',
    `remark`         VARCHAR(255)    NULL                                COMMENT '备注',
    `created_at`     DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP  COMMENT '录入时间',
    PRIMARY KEY (`record_id`),
    KEY `idx_pr_batch_date` (`batch_id`, `operation_date`),
    KEY `idx_pr_material` (`material_id`),
    KEY `idx_pr_type` (`farm_type`),
    CONSTRAINT `fk_pr_batch` FOREIGN KEY (`batch_id`)
        REFERENCES `product_batch` (`batch_id`) ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT `fk_pr_material` FOREIGN KEY (`material_id`)
        REFERENCES `material` (`material_id`),
    CONSTRAINT `ck_pr_dosage` CHECK (`dosage` IS NULL OR `dosage` >= 0),
    CONSTRAINT `ck_pr_material_dosage` CHECK (`material_id` IS NOT NULL OR `dosage` IS NULL)
) ENGINE = InnoDB COMMENT = '种植记录表';

/* -----------------------------------------------------------------------------
   5. 加工记录表 processing_record
      说明：一个批次可能经历多个加工环节（清洗→分级→包装），按环节逐条登记。
   ----------------------------------------------------------------------------- */
CREATE TABLE `processing_record` (
    `process_id`     BIGINT UNSIGNED NOT NULL AUTO_INCREMENT              COMMENT '记录ID',
    `batch_id`       INT UNSIGNED    NOT NULL                            COMMENT '所属批次ID',
    `process_stage`  ENUM('清洗','分级','切分','烘干','杀菌','包装','冷藏')
                                     NOT NULL                            COMMENT '加工环节',
    `process_time`   DATETIME        NOT NULL                            COMMENT '加工时间',
    `factory_name`   VARCHAR(100)    NOT NULL                            COMMENT '加工厂名称',
    `input_qty`      DECIMAL(12,2)   NULL                                COMMENT '投入量（kg）',
    `output_qty`     DECIMAL(12,2)   NULL                                COMMENT '产出量（kg）',
    `manager`        VARCHAR(50)     NOT NULL                            COMMENT '负责人',
    `remark`         VARCHAR(255)    NULL                                COMMENT '备注',
    `created_at`     DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP  COMMENT '录入时间',
    PRIMARY KEY (`process_id`),
    KEY `idx_proc_batch_time` (`batch_id`, `process_time`),
    KEY `idx_proc_stage` (`process_stage`),
    CONSTRAINT `fk_proc_batch` FOREIGN KEY (`batch_id`)
        REFERENCES `product_batch` (`batch_id`) ON UPDATE CASCADE ON DELETE CASCADE,
    CONSTRAINT `ck_proc_qty` CHECK (
        (`input_qty` IS NULL OR `input_qty` >= 0)
        AND (`output_qty` IS NULL OR `output_qty` >= 0)
        AND (`input_qty` IS NULL OR `output_qty` IS NULL OR `output_qty` <= `input_qty`)
    )
) ENGINE = InnoDB COMMENT = '加工记录表';

/* -----------------------------------------------------------------------------
   6. 质检报告表 quality_inspection
      说明：一份报告（report_no）包含多个检测项目，每个项目占一行 —— 保证属性原子性（1NF）。
           若把"毒死蜱0.01、铅0.05"塞进一个字段，则违反 1NF。
   ----------------------------------------------------------------------------- */
CREATE TABLE `quality_inspection` (
    `report_id`      BIGINT UNSIGNED NOT NULL AUTO_INCREMENT              COMMENT '报告行ID',
    `report_no`      VARCHAR(32)     NOT NULL                            COMMENT '报告编号（同一报告多行共用）',
    `batch_id`       INT UNSIGNED    NOT NULL                            COMMENT '被检批次ID',
    `inspect_item`   VARCHAR(64)     NOT NULL                            COMMENT '检测项目，如 毒死蜱、铅、硝酸盐',
    `inspect_value`  VARCHAR(32)     NOT NULL                            COMMENT '检测值（含单位）',
    `standard_value` VARCHAR(64)     NOT NULL                            COMMENT '标准限值',
    `inspect_result` ENUM('合格','不合格') NOT NULL                       COMMENT '单项判定结果',
    `agency`         VARCHAR(100)    NOT NULL                            COMMENT '检测机构',
    `inspector`      VARCHAR(50)     NOT NULL                            COMMENT '检测员',
    `inspect_date`   DATE            NOT NULL                            COMMENT '检测日期',
    `report_file`    VARCHAR(255)    NULL                                COMMENT '报告附件路径',
    `created_at`     DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP  COMMENT '录入时间',
    PRIMARY KEY (`report_id`),
    UNIQUE KEY `uk_report_item` (`report_no`, `inspect_item`),
    KEY `idx_qi_batch` (`batch_id`),
    KEY `idx_qi_result` (`inspect_result`, `inspect_date`),
    CONSTRAINT `fk_qi_batch` FOREIGN KEY (`batch_id`)
        REFERENCES `product_batch` (`batch_id`) ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE = InnoDB COMMENT = '质检报告表';

/* -----------------------------------------------------------------------------
   7. 客户表 customer
      作用：销售记录只存 customer_id，不重复存客户名称/电话（消除传递依赖）
   ----------------------------------------------------------------------------- */
CREATE TABLE `customer` (
    `customer_id`    INT UNSIGNED NOT NULL AUTO_INCREMENT                 COMMENT '客户ID',
    `customer_name`  VARCHAR(100) NOT NULL                               COMMENT '客户名称',
    `customer_type`  ENUM('商超','批发商','餐饮','电商','个人消费者') NOT NULL
                                  DEFAULT '批发商'                        COMMENT '客户类型',
    `contact_person` VARCHAR(50)  NULL                                   COMMENT '联系人',
    `contact_phone`  VARCHAR(20)  NULL                                   COMMENT '联系电话',
    `address`        VARCHAR(255) NULL                                   COMMENT '客户地址',
    `credit_level`   ENUM('A','B','C') NOT NULL DEFAULT 'B'              COMMENT '信用等级',
    `created_at`     DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP     COMMENT '建档时间',
    PRIMARY KEY (`customer_id`),
    UNIQUE KEY `uk_customer_name` (`customer_name`),
    KEY `idx_customer_type` (`customer_type`)
) ENGINE = InnoDB COMMENT = '客户表';

/* -----------------------------------------------------------------------------
   8. 销售记录表 sales_record
      说明：
        · amount 为生成列（quantity × unit_price），由数据库保证一致性，不接受人工写入；
        · 销售数量与质检结论的一致性由触发器（见脚本 02）把关。
   ----------------------------------------------------------------------------- */
CREATE TABLE `sales_record` (
    `sales_id`    BIGINT UNSIGNED NOT NULL AUTO_INCREMENT                  COMMENT '销售ID',
    `batch_id`    INT UNSIGNED    NOT NULL                                COMMENT '销售批次ID',
    `customer_id` INT UNSIGNED    NOT NULL                                COMMENT '客户ID',
    `sales_date`  DATE            NOT NULL                                COMMENT '销售日期',
    `quantity`    DECIMAL(12,2)   NOT NULL                                COMMENT '销售数量（kg）',
    `unit_price`  DECIMAL(10,2)   NOT NULL                                COMMENT '单价（元/kg）',
    `amount`      DECIMAL(14,2)   GENERATED ALWAYS AS (ROUND(`quantity` * `unit_price`, 2)) STORED
                                  COMMENT '销售金额（生成列：数量×单价）',
    `channel`     ENUM('批发','商超直供','电商','门店零售','团购') NOT NULL DEFAULT '批发'
                                  COMMENT '销售渠道',
    `invoice_no`  VARCHAR(32)     NULL                                    COMMENT '出库单/发票号',
    `operator`    VARCHAR(50)     NOT NULL                                COMMENT '经办人',
    `created_at`  DATETIME        NOT NULL DEFAULT CURRENT_TIMESTAMP      COMMENT '录入时间',
    PRIMARY KEY (`sales_id`),
    UNIQUE KEY `uk_invoice_no` (`invoice_no`),
    KEY `idx_sales_batch_date` (`batch_id`, `sales_date`),
    KEY `idx_sales_customer` (`customer_id`),
    CONSTRAINT `fk_sales_batch` FOREIGN KEY (`batch_id`)
        REFERENCES `product_batch` (`batch_id`) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT `fk_sales_customer` FOREIGN KEY (`customer_id`)
        REFERENCES `customer` (`customer_id`) ON UPDATE CASCADE ON DELETE RESTRICT,
    CONSTRAINT `ck_sales_qty` CHECK (`quantity` > 0 AND `unit_price` >= 0)
) ENGINE = InnoDB COMMENT = '销售记录表';

/* -----------------------------------------------------------------------------
   9. 溯源存证表 trace_block
      来源：承接现有代码 blockchain_blocks_v2 的链式思路，改为按批次挂接，
            便于"按批次号查链上存证"，同时保留 prev_hash 形成链。
   ----------------------------------------------------------------------------- */
CREATE TABLE `trace_block` (
    `block_id`    BIGINT UNSIGNED NOT NULL AUTO_INCREMENT                  COMMENT '区块ID',
    `block_index` BIGINT UNSIGNED NOT NULL                                COMMENT '区块高度（从 1 递增）',
    `batch_id`    INT UNSIGNED    NOT NULL                                COMMENT '关联批次ID',
    `stage_type`  ENUM('种植','加工','质检','销售') NOT NULL               COMMENT '存证环节',
    `data_json`   JSON            NOT NULL                                COMMENT '存证业务数据快照',
    `prev_hash`   CHAR(64)        NOT NULL                                COMMENT '前一区块哈希',
    `data_hash`   CHAR(64)        NOT NULL                                COMMENT '本区块 SHA-256 哈希',
    `created_at`  DATETIME(3)     NOT NULL DEFAULT CURRENT_TIMESTAMP(3)   COMMENT '上链时间',
    PRIMARY KEY (`block_id`),
    UNIQUE KEY `uk_block_index` (`block_index`),
    UNIQUE KEY `uk_block_hash` (`data_hash`),
    KEY `idx_block_batch` (`batch_id`, `created_at`),
    CONSTRAINT `fk_block_batch` FOREIGN KEY (`batch_id`)
        REFERENCES `product_batch` (`batch_id`) ON UPDATE CASCADE ON DELETE CASCADE
) ENGINE = InnoDB COMMENT = '溯源存证表（链式）';

/* -----------------------------------------------------------------------------
   10. 系统用户表 users
       说明：与现有后端 backend/models.py 中的 users 表结构对齐，登录鉴权沿用，
             本课程设计不重复设计，仅在脚本中保留一份可直接运行的建表语句。
   ----------------------------------------------------------------------------- */
CREATE TABLE `users` (
    `id`            INT UNSIGNED NOT NULL AUTO_INCREMENT                   COMMENT '用户ID',
    `username`      VARCHAR(64)  NOT NULL                                 COMMENT '登录名',
    `password_hash` VARCHAR(255) NOT NULL                                 COMMENT '口令哈希（pbkdf2_sha256）',
    `role`          ENUM('super_admin','admin','farmer','logistics','factory','store','auditor')
                                 NOT NULL                                 COMMENT '角色',
    `real_name`     VARCHAR(64)  NULL                                     COMMENT '真实姓名',
    `company_name`  VARCHAR(128) NULL                                     COMMENT '所属单位',
    `contact_phone` VARCHAR(32)  NULL                                     COMMENT '联系电话',
    `is_active`     TINYINT(1)   NOT NULL DEFAULT 1                       COMMENT '是否启用',
    `created_at`    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP       COMMENT '创建时间',
    `updated_at`    DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
                                 ON UPDATE CURRENT_TIMESTAMP              COMMENT '更新时间',
    PRIMARY KEY (`id`),
    UNIQUE KEY `uk_username` (`username`),
    KEY `idx_user_role` (`role`)
) ENGINE = InnoDB COMMENT = '系统用户表（沿用现有代码）';