"""物趣智联常量（兼容逗宠机器人与宠物智能喂食器）"""
DOMAIN = "wuqu_zhilian"

CONF_FAMILY_ID = "family_id"
CONF_FAMILY_NAME = "family_name"

MIN_UPDATE_INTERVAL = 30

# 物模型常用属性名
PROP_BATTERY = "BatteryPercentage"
PROP_PETTING = "Petting"
PROP_PICTURE = "pictureUrl"
PROP_DO_FEED = "doFeed"

# Petting 枚举：0=停止 1=开始 2=正在逗宠(设备上报态)
PETTING_ON_VALUES = ("1", "2")

# 枚举属性 → select 实体
ENUM_SELECT_PROPS = {
    "infraredVision": ("红外夜视", [("0", "关闭"), ("1", "开启"), ("2", "自动")]),
    "ppi": ("清晰度", [("0", "高"), ("1", "中"), ("2", "低")]),
    "sensitivity": ("移动侦测灵敏度", [("0", "关闭"), ("1", "低"), ("2", "中"), ("3", "高")]),
    "motorControl": ("云台控制", [("0", "停止"), ("1", "向上"), ("2", "向下"), ("3", "向左"), ("4", "向右")]),
}
MOTOR_DIRECTIONS = ("1", "2", "3", "4")
MOTOR_AUTO_STOP_SECONDS = 3

# 数值属性 → number 实体：prop: (名称, min, max, step)
NUMBER_PROPS = {
    "volume": ("音量", 0, 100, 1),
    "voicePlayNumber": ("语音播报次数", 0, 3, 1),
    "motorPointIndex": ("云台收藏点", 0, 6, 1),
    "deviceTips": ("设备提示", 0, 2, 1),
}

# 只读数值属性 → sensor 实体
NUMERIC_SENSOR_PROPS = {
    "BatteryPercentage": "电池电量",
    "batteryPercent": "电量",
    "rssi": "信号强度",
    "todayFeedCount": "今日用餐份数",
    "doFeedHistory": "喂食记录份数",
    "leftSpeed": "左轮速度",
    "rightSpeed": "右轮速度",
}

# 可读状态 → binary_sensor 实体
BINARY_SENSOR_PROPS = {
    "feedState": "用餐状态",
}

# 布尔控制属性 → switch 实体
BOOLEAN_SWITCH_PROPS = {
    "audio": "语音",
    "motionDetect": "移动侦测",
    "feedSlowSpeed": "慢速喂食",
    "lowPowerRemind": "缺电提醒",
    "stuckRemind": "卡粮提醒",
    "adapterPowerSupply": "适配器供电",
    "czlLowFoodRemind": "缺粮提醒",
    "czlStuckRemind": "卡粮提醒(旧)",
    "charge": "充电",
}

COMMAND_REFRESH_DELAY = 4
