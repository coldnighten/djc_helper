# DNF蚊子腿小助手 - 精简版设计文档

**日期**：2026-07-01
**版本**：1.0
**状态**：待审查

---

## 一、项目背景与目标

### 背景

DNF蚊子腿小助手是一个用于自动化完成DNF游戏中各种"蚊子腿"（小型福利）活动的工具。原项目包含付费体系（按月付费+自动更新DLC），所有短期活动（16个）需要付费才能使用。

### 目标

将工具精简为完全免费的开源版本，移除所有付费相关功能，让所有活动（包括原本付费的16个短期活动）均可免费执行。同时保持代码整洁，便于后续开发活动自动发现功能。

### 范围边界

**保留**：
- 所有活动执行逻辑（签到、领奖、兑换等）
- 多账号、多进程并行执行
- 配置工具核心功能（账号管理、活动选择、日志查看）
- QQ登录、skey/pskey认证
- 版本更新检查（手动更新提示，不含DLC自动更新）
- 云配置（用于远程调整非付费配置，如黑名单、Chrome版本等）
- 心悦组队匹配、编年史自动匹配等实用功能

**移除**：
- 按月付费门禁（所有活动免费）
- 自动更新DLC（删除工具本体和相关逻辑）
- 卡密/直接购买UI和流程
- 付费服务器查询
- 作者自用脚本（sell_cards.py）
- 付费指引资料目录

### 成功标准

1. 所有活动（含原本付费活动）可正常执行
2. 配置工具启动无付费相关报错
3. 主程序运行无付费相关报错
4. 打包体积明显减小
5. 现有单元测试全部通过

---

## 二、方案选择

### 备选方案对比

| 方案 | 描述 | 优点 | 缺点 |
|------|------|------|------|
| 方案一：激进删除 | 一次性删除所有付费相关代码 | 代码彻底干净，维护简单 | 改动量大，风险高，难回退 |
| 方案二：保守禁用 | 保留代码，仅禁用门禁 | 改动极小，风险最低 | 代码冗余，体积不减 |
| **方案三：渐进式清理**（推荐） | 分三阶段逐步清理 | 风险可控，每阶段可验证，最终干净 | 需分多次执行 |

### 选择方案三的理由

1. 项目代码量大（djc_helper.py 超1万行），激进删除容易遗漏依赖
2. 阶段一完成后功能已可用，后续清理可从容进行
3. 便于在过程中发现问题及时调整
4. 每阶段都有明确的验证点

---

## 三、详细设计

### 阶段一：禁用付费门禁

**目标**：让所有活动免费执行，最小化改动。

#### 3.1.1 修改 `dao.py` - `BuyInfo.is_active()`

**文件**：`/workspace/dao.py`

修改 `BuyInfo.is_active()` 方法，使其始终返回 `True`：

```python
# 修改前
def is_active(self, bypass_run_from_src=False) -> bool:
    if not bypass_run_from_src and run_from_src():
        return True
    return self.expire_at is not None and get_now() < self.expire_at

# 修改后
def is_active(self, bypass_run_from_src=False) -> bool:
    return True  # 所有活动免费执行
```

#### 3.1.2 修改 `djc_helper.py` - 活动执行逻辑

**文件**：`/workspace/djc_helper.py`

位置：`get_activity_funcs_to_run()` 方法（约第574行）

确保所有活动（包括付费活动）都被包含在执行列表中，移除 `is_active()` 判断。

现有逻辑会根据 `user_buy_info.is_active()` 判断是否加入付费活动，修改后无需判断，全部执行。

#### 3.1.3 修改 `main_def.py` - 付费提示弹窗

**文件**：`/workspace/main_def.py`

位置：`show_pay_info()` 方法（约第1289-1420行）

跳过付费过期提示、劝付费文案、DLC未购买提示等弹窗。直接让方法返回，不执行任何付费相关的弹窗逻辑。

#### 3.1.4 验证方法

阶段一完成后，运行主程序：
1. 检查启动日志无付费相关警告
2. 配置账号后执行活动，确认付费活动（如DNF助手编年史）可正常执行
3. 检查配置工具启动无报错

---

### 阶段二：删除无用文件

**目标**：删除与付费功能直接相关的独立文件。

#### 3.2.1 待删除的完整文件

| 文件/目录 | 说明 | 删除原因 |
|-----------|------|----------|
| `sell_cards.py` | 作者自用卖卡脚本 | 普通用户完全无用 |
| `auto_updater.py` | DLC自动更新工具 | 付费功能，不再需要 |
| `auto_updater_demo.py` | DLC自动更新演示 | 付费功能演示 |
| `付费指引/` 整个目录 | 付费指引文档和图片 | 付费相关资料 |
| `utils/hdiffz.exe` | 增量更新工具 | DLC增量更新使用 |
| `utils/hpatchz.exe` | 增量更新工具 | DLC增量更新使用 |
| `utils/upx.exe` | 加壳压缩工具 | DLC打包使用 |
| `使用教程/视频教程_自动更新DLC.url` | DLC视频教程 | 付费相关教程 |
| `utils/auto_updater_changelog.MD` | DLC更新日志 | 付费功能日志 |

#### 3.2.2 需同步清理的引用

**文件**：`/workspace/util.py`

删除以下函数：
- `exists_auto_updater_dlc()`
- `exists_auto_updater_dlc_and_not_empty()`
- `auto_updater_path()`
- `auto_updater_latest_path()`

**文件**：`/workspace/main_def.py`

删除以下函数和逻辑：
- `try_auto_update()`
- `try_auto_update_ignore_permission_on_special_case()`
- 自动更新DLC调用流程（约1600-1730行）
- `has_buy_auto_updater_dlc()`
- `has_buy_auto_updater_dlc_and_query_ok()`

#### 3.2.3 验证方法

阶段二完成后：
1. 检查无 `ImportError`，所有引用均已清理
2. 主程序正常启动
3. 配置工具正常启动
4. 活动执行无异常

---

### 阶段三：清理UI和配置

**目标**：彻底清理付费相关的UI、配置和数据结构。

#### 3.3.1 `config_ui.py` 清理

**文件**：`/workspace/config_ui.py`

删除整个"付费相关"Tab页及其相关组件：

| 待删除内容 | 位置说明 |
|-----------|----------|
| 付费错误码常量 | 约143-150行 |
| 付费项目价格表 | 约153-184行 |
| `PayRequest`/`PayResponse` 等类 | 约187-213行 |
| `GetBuyInfoThread` 类 | 约222-289行 |
| 卡密购买区域 | `collapsible_box_buy_card_secret` |
| 使用卡密区域 | `collapsible_box_use_card_secret` |
| 直接购买区域 | "购买付费内容"折叠框 |
| 切换卡密/直接购买按钮 | `btn_toggle_card_secret` |
| `buy_auto_updater_dlc()` 方法 | 约1050行 |
| `pay_by_month()` 方法 | 约1087行 |
| 使用卡密流程方法 | 约1125-1212行 |
| 直接购买流程方法 | 约1244-1363行 |
| `toggle_card_secret()` 方法 | 约1449行 |
| 支付宝红包图片展示 | 约1465行 |
| "查看付费指引"按钮 | 约652行 |

#### 3.3.2 `config_cloud.py` 清理

**文件**：`/workspace/config_cloud.py`

移除以下字段和类：
- `enable_card_secret`
- `enable_pay_directly`
- `show_card_secret_first`
- `enable_alipay_redpacket`
- `enable_recommend_reward`
- `dlc_prefer_alist`
- `dlc_enable_incremental_update`
- `try_auto_update_ignore_permission`
- `TryAutoUpdateIgnorePermissionConfig` 类
- `auto_updater_dlc_purchase_url`
- `pay_by_month_purchase_url`
- `maintaining_payment_name_list`
- `on_config_update()` 中的购买链接覆盖逻辑

同步清理 `config.cloud.toml` 中对应配置项。

#### 3.3.3 `dao.py` 清理

**文件**：`/workspace/dao.py`

移除以下类：
- `BuyInfo`
- `BuyRecord`
- `OrderInfo`
- `CardSecret`
- `CardSecretUseDetail`

#### 3.3.4 `server.py` 清理

**文件**：`/workspace/server.py`

移除：
- `pay_server_port = "8438"`
- `get_pay_server_addr()`

**注意**：保留 `match_server_port` 和 `alist_server_port`（心悦组队匹配和alist服务与付费无关）。

#### 3.3.5 `main_def.py` 清理

**文件**：`/workspace/main_def.py`

移除以下方法：
- `try_report_pay_info()` - 付费信息上报
- `show_pay_info()` - 付费信息展示
- `get_user_buy_info()` - 获取用户付费信息
- `get_user_buy_info_from_server()` - 从服务器查询付费信息
- `try_add_extra_times()` - DLC赠送月数逻辑
- `try_notify_new_pay_info()` - 新购买到账提醒

#### 3.3.6 `db.py` 清理

**文件**：`/workspace/db.py`

移除 `UserBuyInfoDB` 类。

#### 3.3.7 `show_usage.py` 清理

**文件**：`/workspace/show_usage.py`

移除付费用户统计相关：
- `auto_updater_usage_counter_name_prefix`
- `active_monthly_pay_user_usage_counter_name_prefix`

#### 3.3.8 `config.py` 清理

**文件**：`/workspace/config.py`

移除付费相关配置项：
- `notify_pay_expired_in_days` - 付费过期提前提醒天数
- `enable_alipay_redpacket_v3` - 支付宝红包推广图片

**注意**：以下配置为活动功能配置，**不属于付费功能，予以保留**：
- `majieluo_send_card_target_qq` / `xinyue_send_card_target_qq` - 集卡活动送卡目标
- `auto_send_card_target_qqs` - 自动送卡目标列表
- `cost_all_cards_and_do_lottery_on_last_day` - 活动最后一天消耗卡牌
- `enable_send_card_by_request` - 通过索取方式送卡
- `majieluo_invite_uin_list` - 马杰洛邀请列表
- `MajieluoConfig` 类 - 马杰洛活动配置

同步清理 `config.toml` 和 `config.example.toml` 中付费相关配置项。

#### 3.3.9 验证方法

阶段三完成后：
1. 配置工具启动正常，无付费Tab
2. 主程序启动正常，无付费相关日志
3. 活动执行正常
4. 运行现有单元测试，确保通过

---

## 四、测试与验证策略

### 4.1 阶段一验证

| 验证项 | 验证方法 | 通过标准 |
|--------|----------|----------|
| 启动无报错 | 运行 `python main.py` | 无 `ImportError`、无付费相关警告 |
| 配置工具正常 | 运行配置工具 | UI正常显示，无付费Tab报错 |
| 付费活动可执行 | 配置一个账号，执行包含付费活动的运行 | DNF助手编年史等付费活动正常执行 |
| 单元测试通过 | 运行现有测试 | 所有测试通过 |

### 4.2 阶段二验证

| 验证项 | 验证方法 | 通过标准 |
|--------|----------|----------|
| 无引用错误 | 全局搜索被删文件的引用 | 无残留引用 |
| 启动正常 | 运行主程序和配置工具 | 无报错 |
| 活动执行正常 | 执行全量活动 | 无异常 |
| 文件列表检查 | 确认删除文件已不存在 | 目标文件均已删除 |

### 4.3 阶段三验证

| 验证项 | 验证方法 | 通过标准 |
|--------|----------|----------|
| 配置工具无付费Tab | 打开配置工具 | 付费相关Tab和按钮全部消失 |
| 无付费相关日志 | 运行主程序查看日志 | 无"付费"、"DLC"、"卡密"等关键词 |
| 配置文件干净 | 检查 config.toml | 无付费相关配置项 |
| 单元测试通过 | 运行全部测试 | 所有测试通过 |
| 活动执行完整 | 执行所有活动一轮 | 全部活动正常完成 |

---

## 五、风险与应对

| 风险 | 概率 | 影响 | 应对措施 |
|------|------|------|----------|
| 删除文件后有遗漏引用 | 中 | 启动报错 | 用IDE全局搜索，逐文件验证 |
| `djc_helper.py` 中付费门禁逻辑复杂，修改后引入bug | 高 | 部分活动无法执行 | 阶段一改动最小化，仅改 `is_active()` 返回值，不动活动逻辑 |
| `config_ui.py` 删除付费Tab后布局错乱 | 中 | UI显示异常 | 逐步删除，每删一部分验证一次 |
| 数据库迁移问题（删除UserBuyInfoDB） | 低 | 旧用户升级报错 | 保留空的DB类或做迁移兼容 |

---

## 六、后续计划

完成精简后，下一个子项目是：**活动自动发现（B选项）**

目标：从DNF官网、助手APP等平台自动发现新上线的活动ID，减少手动添加的工作量。

具体设计将在单独的头脑风暴会话中进行。

---

**文档结束**
