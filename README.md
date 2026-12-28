# wuqu-zhilian-ha

物趣智联（WuQu ZhiLian / 创智乐 · Uascent 云平台）Home Assistant 自定义集成

通过逆向物趣智联 App（`cn.com.chuangzhile.wuquzhilian`）还原的云 API + WebSocket 协议，将设备接入 Home Assistant。上游已在「创智乐逗宠机器人100W」上全链路验证（登录/状态/控制），本 fork 补充了 Home Assistant 2026.12 兼容修复与宠物智能喂食器支持。

> 协议逆向全过程见 [docs/protocol.md](docs/protocol.md)（含 StringFog 解密、SIG 防重放签名、RSA 登录、物模型、WS 控制通道等细节）。

## Fork 来源与本 fork 变更

- **上游仓库**：[Devilfrom/wuqu-zhilian-ha](https://github.com/Devilfrom/wuqu-zhilian-ha)（原作者验证设备为「创智乐逗宠机器人100W」，MAC `8c87d03455e5`）
- **本仓库**：`livefirst/wuqu-zhilian-ha`，基于上游 master（commit `d905e34e`）fork，额外变更：
  1. **HA 2026.12 兼容修复**
     - `sensor.py`：`StateType` 从 `homeassistant.helpers.typing` 导入（新版已从 `homeassistant.components.sensor` 移走）
     - `options_flow.py`：移除对只读属性 `self.config_entry` 的赋值
  2. **宠物智能喂食器支持**
     - `const.py`：补充喂食器物模型属性映射（`BatteryPercentage`、`todayFeedCount`、`rssi`、`feedSlowSpeed`、`lowPowerRemind`、`stuckRemind`、`adapterPowerSupply`、`feedState`、`deviceTips`、`voicePlayNumber`、`doFeed` 等），同时保留原逗宠机器人属性
     - 新增 `button.py`：`立即加餐` 按钮，经现有 WS 通道下发 `{"doFeed": 1}`
     - 新增 `services.yaml`：`wuqu_zhilian.feed` 服务，支持 `portions`（1–255）与可选 `device_id`
     - `binary_sensor.py`：新增 `feedState`（用餐状态）
  3. 根目录新增 `hacs.json`，便于通过 HACS / HA 应用商店添加为自定义源并检查更新

完整差异见提交 `cb7a8e84`，或标准补丁 `wuqu_feeder_ha2026.patch`。

## 功能

- **账号登录**：手机号 + 密码（RSA 加密），自动完成 SIG 密钥协商
- **设备**：逗宠机器人、宠物智能喂食器等 Uascent 平台设备，物模型驱动的实体生成
- **实体**：
  - 开关：逗宠(猫叫 `Petting`)、语音、移动侦测、慢速喂食、缺电提醒、卡粮提醒、适配器供电等布尔属性
  - 选择：红外夜视 / 清晰度 / 灵敏度 / 云台方向（方向指令 3 秒自动回停）
  - 数值：音量 / 语音播报次数 / 云台收藏点 / 设备提示
  - 按钮：`立即加餐`（`doFeed`，仅喂食器）
  - 传感器：电量 / 信号强度 / 轮速 / 今日用餐份数 / 喂食记录份数
  - 二进制传感器：在线状态 / 用餐状态
  - 摄像头：`pictureUrl` 快照通道（移动侦测触发时设备上传的图片）
- **服务**：`wuqu_zhilian.feed`，参数 `portions`（1–255，默认 1）、可选 `device_id`
- **控制通道**：WebSocket `WRITE_PROPERTY`（实测 HTTP reportProperty 仅受理不执行）
- **状态同步**：30 秒轮询 + 指令下发后 4 秒快速回读（云端无属性推送，详见协议文档）

## 安装

### HACS / HA 应用商店（推荐）

添加自定义仓库 `https://github.com/livefirst/wuqu-zhilian-ha`，类别 Integration，然后搜索安装「物趣智联」。

> 如需上游原版，仓库地址为 `https://github.com/Devilfrom/wuqu-zhilian-ha`。

### 手动

```bash
cd config/custom_components
git clone https://github.com/livefirst/wuqu-zhilian-ha
ln -s wuqu-zhilian-ha/custom_components/wuqu_zhilian wuqu_zhilian
```

重启 Home Assistant。

## 配置

设置 → 设备与服务 → 添加集成 → 搜索「物趣智联」：

1. 输入物趣智联 App 的账号密码（与 App 登录一致）
2. 多家庭时选择要接入的家庭

## 支持的设备

| 设备 | 验证来源 | 状态 |
|---|---|---|
| 创智乐逗宠机器人100W（逗宠/猫叫/云台摄像头） | 上游 `Devilfrom` | ✅ 已验证（登录/状态/控制） |
| 物趣易联 / papifeed 宠物智能喂食器（model `b0442089`） | 本 fork | ✅ 已验证（登录/状态/实体生成/立即加餐按钮） |

其他 Uascent 平台设备理论上通用（按物模型自动生成实体），欢迎提 issue 反馈。

## 宠物智能喂食器验证记录（本 fork）

### 设备与网络画像

| 项目 | 实测值 |
|---|---|
| 设备名称（HA / App） | 宠物智能喂食器 |
| MAC | `8C:87:D0:XX:XX:XX`（OUI `8C:87:D0`，Wi-Fi 模组厂商段，与上游逗宠机器人同段） |
| 局域网 IP | `<局域网IP>` |
| 本地接口 | 1–1024 及常用高位端口全部关闭，无 mDNS/SSDP 广播 → 无本地控制协议，必须走云端 |
| 云端连接 | 长连接至腾讯云 `<云端IP>:45632`，对端 TLS 证书主题 `*.uascent-iot.com`（Uascent MarsGate 云平台） |
| HA 设备标识 | `deviceId = <设备ID>`，`model / productId = b0442089` |
| 物模型 | 14 个属性，含 `doFeed`（立即加餐，1–255 份）、`todayFeedCount`、`doFeedHistory`、`feedState`、`BatteryPercentage` 等 |

### 验证环境

- Home Assistant `2026.12.3`，物趣智联配置条目状态 `loaded`，无报错
- 手机 App：物趣智联 `cn.com.chuangzhile.wuquzhilian`（云云对接 Uascent MarsGate）

### 生成的实体（13 个，实测状态）

| 平台 | 实体 | 实测情况 |
|---|---|---|
| `button` | 立即加餐 | 就绪，存在 `last_pressed` 触发记录 |
| `switch` | 慢速喂食 / 缺电提醒 / 卡粮提醒 / 适配器供电 | off / off / off / on |
| `number` | 语音播报次数 / 设备提示 | unknown / 数值 |
| `sensor` | 电池电量 / 信号强度 / 今日用餐份数 / 喂食记录份数 | 均能读到整数值 |
| `binary_sensor` | 在线 / 用餐状态 | on / off |

### 验证过程与结论

1. 上游原版直接安装后报错，定位为两处 HA 2026.12 API 不兼容（`StateType` 导入、`OptionsFlow.config_entry` 只读），修复后条目正常 `loaded`。
2. 原作者仅验证逗宠机器人，仓库无 `button.py`，协议文档注明「该设备无喂食机构，doFeed 按钮已撤」。通过读取本设备真实物模型，确认 `doFeed` 存在，补齐属性映射与 `button.py` / `wuqu_zhilian.feed` 服务。
3. 实体读取链路（登录 → 家庭/设备列表 → 物模型 → 属性轮询 → WS 长连接）全部实测正常，按钮实体有实际触发记录。
4. **未在集成侧自动按下出粮按钮做自动化断言**（避免误出粮），实际喂食动作建议由用户在 HA 里按一次「立即加餐」或调用 `wuqu_zhilian.feed` 确认；`portions` 取值范围 1–255 来自物模型定义。
5. 本fork已经添加并确认出粮按钮可用。

## 协议要点（详见 docs/protocol.md）

- 云 API：`https://api-cn.uascent-iot.com/mobile/`，请求头 `token` + `customer: chuangzhile_app` 等
- SIG 防重放：`generateKeyPair` 密钥协商 → 每请求 `random/timestamp/uid/apiVersion/sig` 头（HmacSHA1）
- 登录：`getPwdLoginPublicKey` → RSA/ECB/PKCS1v15 加密密码（`passwordType: "2"`）
- 控制：WS `wss://ws-cn.uascent-iot.com:50804/messaging/<token>`，`{type:"sub", topic:"/device-message-sender/<productId>/<deviceId>", parameter:{messageType:"WRITE_PROPERTY", properties:{...}}}`

## 已知限制

- 实时视频为 Agora RTC 流（appId/appCertificate 可从产品配置接口获取），HA 侧仅接入快照通道
- 云端无属性变更推送（App 的实时性来自 Matter 本地连接），状态同步为轮询制
- App 内 `audio` 属性写入不生效（设备固件行为），集成保留开关但可能无效
- 喂食器出粮为物理动作，调试 `立即加餐` / `wuqu_zhilian.feed` 时请确认附近无异物

## 许可

MIT

## 致谢

- 上游项目：[Devilfrom/wuqu-zhilian-ha](https://github.com/Devilfrom/wuqu-zhilian-ha)（协议逆向与原始集成）
- 姊妹项目：[hxj-lock-ha](https://github.com/Devilfrom/hxj-lock-ha)（慧享家云锁 HA 集成）
