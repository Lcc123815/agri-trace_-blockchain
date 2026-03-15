export const ROLE_LABELS = {
  farmer: '农户',
  logistics: '运输方',
  factory: '工厂',
  store: '商店',
}

export const ROLE_ENDPOINTS = {
  farmer: {
    tasks: '/api/farmer/assigned-products',
    history: '/api/farmer/completed-tasks',
    submit: '/api/trace/farmer/submit',
    nextLabel: '运输方交接二维码',
  },
  logistics: {
    tasks: null,
    history: '/api/logistics/completed-tasks',
    submit: '/api/trace/logistics/submit',
    nextLabel: '工厂交接二维码',
  },
  factory: {
    tasks: null,
    history: '/api/factory/completed-tasks',
    submit: '/api/trace/factory/submit',
    nextLabel: '商店交接二维码',
  },
  store: {
    tasks: null,
    history: '/api/store/completed-tasks',
    submit: '/api/trace/store/submit',
    nextLabel: '消费者溯源码',
  },
}

export function getSubmitFields(role) {
  if (role === 'farmer') {
    return [
      { key: 'planting_location', label: '作物产地', required: true, placeholder: '点击获取当前定位', type: 'location' },
      { key: 'planting_date', label: '种植日期', required: true, placeholder: '请选择种植日期', type: 'date' },
      {
        key: 'planting_method',
        label: '种植方式',
        required: true,
        placeholder: '请选择种植方式',
        type: 'select',
        options: ['有机种植', '绿色种植', '露天种植', '大棚种植', '其他'],
      },
    ]
  }

  if (role === 'logistics') {
    return [
      { key: 'vehicle_info', label: '车辆信息', required: true, placeholder: '例如 粤A12345 冷链车' },
      { key: 'driver_name', label: '司机姓名', required: true, placeholder: '默认带出当前账号姓名' },
      { key: 'driver_phone', label: '司机电话', required: true, placeholder: '默认带出当前账号电话' },
      { key: 'departure_time', label: '发车时间', required: true, placeholder: '默认带出当前时间，可按实际修改' },
      { key: 'estimated_arrival', label: '预估运输时长', required: true, placeholder: '例如 6小时 / 1天8小时' },
      { key: 'transport_temp', label: '运输温度', required: false, placeholder: '请输入温度数值', unit: '℃' },
      { key: 'transport_distance', label: '运输距离', required: false, placeholder: '请输入距离数值', unit: '公里' },
      { key: 'remarks', label: '补充说明', required: false, placeholder: '例如 路况、交接异常' },
    ]
  }

  if (role === 'factory') {
    return [
      {
        key: 'process_method',
        label: '加工工艺',
        required: true,
        placeholder: '请选择加工方式',
        type: 'select',
        options: ['清洗', '分拣', '切配', '杀菌', '烘干', '冷藏锁鲜', '真空包装', '速冻加工', '其他'],
      },
      { key: 'process_time', label: '加工日期', required: true, placeholder: '请选择加工日期', type: 'date' },
      {
        key: 'quality_report',
        label: '质检报告',
        required: true,
        placeholder: '请输入质检结论或编号',
      },
      { key: 'batch_number', label: '批次编号', required: false, placeholder: '请输入工厂批次编号' },
      {
        key: 'shelf_life',
        label: '保质期',
        required: false,
        placeholder: '请选择保质期',
        type: 'select',
        options: ['3天', '7天', '15天', '30天', '60天', '90天', '180天', '12个月'],
      },
      {
        key: 'package_spec',
        label: '包装规格',
        required: false,
        placeholder: '请选择包装规格',
        type: 'select',
        options: ['250g/袋', '500g/袋', '1kg/袋', '2kg/箱', '5kg/箱', '10kg/箱'],
      },
      { key: 'remarks', label: '补充说明', required: false, placeholder: '例如 加工异常、复检说明' },
    ]
  }

  return [
    { key: 'storage_time', label: '入库日期', required: true, placeholder: '请选择入库日期', type: 'date' },
    {
      key: 'shelf_location',
      label: '货架位置',
      required: false,
      placeholder: '请选择货架位置',
      type: 'select',
      options: ['A区-01货架', 'A区-02货架', 'A区-03货架', 'B区-01货架', 'B区-02货架', '冷柜-01', '冷柜-02', '端架陈列'],
    },
    { key: 'sale_price', label: '销售价格', required: false, placeholder: '请输入价格数值', unit: '元/斤' },
    { key: 'stock_quantity', label: '库存数量', required: false, placeholder: '请输入库存数值', unit: '箱' },
    {
      key: 'storage_condition',
      label: '储存条件',
      required: false,
      placeholder: '请选择储存条件',
      type: 'select',
      options: ['常温通风', '阴凉避光', '阴凉冷藏 4℃', '冷藏 0-4℃', '冷冻 -18℃', '恒温陈列'],
    },
    { key: 'remarks', label: '补充说明', required: false, placeholder: '例如 陈列区域、促销信息' },
  ]
}
