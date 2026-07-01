from __future__ import annotations

import os
from datetime import datetime, timedelta
from os import path

import toml

from const import downloads_dir
from data_struct import ConfigInterface
from download import download_github_raw_content
from first_run import is_first_run_in
from log import color, logger
from update import version_less
from util import async_call, get_url_config_path, parse_time, try_except


class BlackListConfig(ConfigInterface):
    def __init__(self):
        # 封禁于
        self.ban_at = "2020-01-01"
        # QQ
        self.qq = ""
        # 昵称
        self.nickname = ""
        # 原因
        self.reason = ""


# [已删除] TryAutoUpdateIgnorePermissionConfig 类 - 付费相关功能已移除


class ChromeVersionReplaceRule(ConfigInterface):
    def __init__(self):
        # 有问题的chrome大版本列表，如110版本在部分win7电脑上无法正常使用
        self.troublesome_major_version_list: list[int] = []
        # 用于替换的可用chrome大版本
        self.valid_chrome_version: int = 0


# 远程配置，方便动态调整部分配置
class ConfigCloud(ConfigInterface):
    def __init__(self):
        # 是否已经从配置文件中加载
        self.loaded = False

        # 新增的服务器IP列表
        self.server_ip_list: list[str] = []

        # [已删除] enable_card_secret - 付费相关功能已移除
        # [已删除] enable_pay_directly - 付费相关功能已移除
        # [已删除] show_card_secret_first - 付费相关功能已移除
        # [已删除] enable_alipay_redpacket - 付费相关功能已移除

        # 新增的黑名单
        self.black_list: list[BlackListConfig] = []

        # [已删除] dlc_prefer_alist - 付费相关功能已移除
        # [已删除] dlc_enable_incremental_update - 付费相关功能已移除
        # [已删除] enable_recommend_reward - 付费相关功能已移除
        # [已删除] try_auto_update_ignore_permission - 付费相关功能已移除

        # chrome版本强制更换，用于处理新升级chrome后，部分电脑上无法正常使用的情况下可以远程降级为可用的其他版本，在新版本发布前减少影响
        self.chrome_version_replace_rule = ChromeVersionReplaceRule()

        # [已删除] auto_updater_dlc_purchase_url - 付费相关功能已移除
        # [已删除] pay_by_month_purchase_url - 付费相关功能已移除
        # [已删除] maintaining_payment_name_list - 付费相关功能已移除

    def fields_to_fill(self):
        return [
            ("black_list", BlackListConfig),
        ]

    def on_config_update(self, raw_config: dict):
        url_config_filepath = get_url_config_path()
        if os.path.isfile(url_config_filepath):
            try:
                with open(url_config_filepath, encoding="utf-8-sig") as url_config_file:
                    url_config = toml.load(url_config_file)
                    # [已删除] auto_updater_dlc_purchase_url 和 pay_by_month_purchase_url 的覆盖逻辑 - 付费相关功能已移除
                    if "netdisk_link" in url_config:
                        self.netdisk_link = url_config["netdisk_link"]
            except Exception:
                pass


# 配置保存路径
save_dir = downloads_dir
# 配置文件名
cloud_config_filename = "config.cloud.toml"

g_config_cloud = ConfigCloud()


# 获取远程配置，首次调用时会触发加载
def config_cloud() -> ConfigCloud:
    if not g_config_cloud.loaded:
        load_config_cloud()

    return g_config_cloud


# 读取远程config
def load_config_cloud():
    global g_config_cloud

    # 尝试读取远程配置
    try:
        raw_config = toml.load(path.join(save_dir, cloud_config_filename))
        g_config_cloud.auto_update_config(raw_config)
    except Exception as e:
        logger.debug("读取远程配置失败", exc_info=e)

    try_update_config_cloud()

    # 标记为已经初始化完毕
    g_config_cloud.loaded = True


@try_except()
def try_update_config_cloud(async_update=True):
    if not is_first_run_in("同步远程配置", timedelta(minutes=10)):
        return

    if async_update:
        logger.info("尝试异步从github下载最新的远程配置，供下次读取使用（主要是为了避免影响其他流程）")
        async_call(download_github_raw_content, cloud_config_filename, save_dir)
    else:
        logger.info("尝试同步从github下载最新的远程配置，方便立即使用")
        download_github_raw_content(cloud_config_filename, save_dir)


if __name__ == "__main__":
    load_config_cloud()
    logger.info(f"{g_config_cloud}")

    # [已删除] auto_updater_dlc_purchase_url 和 pay_by_month_purchase_url 的测试打印 - 付费相关功能已移除

    from util import pause

    pause()
