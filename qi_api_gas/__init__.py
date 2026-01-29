from nonebot import on_command, on_message, require
from nonebot.rule import to_me
from nonebot.adapters.onebot.v11 import MessageEvent, GroupMessageEvent, Bot
from nonebot.params import CommandArg
from nonebot.log import logger
from nonebot.plugin import PluginMetadata
import json
import os

# 加载调度器
require("nonebot_plugin_apscheduler")
from nonebot_plugin_apscheduler import scheduler

# 引入工具函数
from src.utils.message_fx import send_combined_message

# 引入模块
from .datasource import DataSource
from .config import config_manager

# 插件元数据
__plugin_meta__ = PluginMetadata(
    name="API 调用与触发",
    description="自由添加 API 结构，获取数据和解析返回样式，添加触发方式，自动触发对应 API 获取数据并按对应格式发送",
    usage="api添加 <名称> <URL> <方法> <请求头> <请求参数> <请求体> <解析规则> <响应格式>\napi编辑 <名称> <键> <值>\napi删除 <名称>\napi列表\ntrigger添加 <API名称> <触发类型> <触发配置>\ntrigger删除 <索引>\ntrigger列表",
    extra={}
)

# API 管理命令
api_add = on_command("api添加", priority=10, block=True)
api_edit = on_command("api编辑", priority=10, block=True)
api_delete = on_command("api删除", priority=10, block=True)
api_list = on_command("api列表", priority=10, block=True)

# 触发方式管理命令
trigger_add = on_command("trigger添加", priority=10, block=True)
trigger_delete = on_command("trigger删除", priority=10, block=True)
trigger_list = on_command("trigger列表", priority=10, block=True)

# 菜单命令
menu_cmd = on_command("api菜单", priority=10, block=True)

@menu_cmd.handle()
async def handle_menu(event: MessageEvent, bot: Bot):
    """处理菜单命令"""
    menu = "API 插件菜单:\n"
    menu += "1. api添加 <名称> <URL> <方法> <请求头> <请求参数> <请求体> <解析规则> <响应格式>\n"
    menu += "2. api编辑 <名称> <键> <值>\n"
    menu += "3. api删除 <名称>\n"
    menu += "4. api列表\n"
    menu += "5. trigger添加 <API名称> <触发类型> <触发配置>\n"
    menu += "6. trigger删除 <索引>\n"
    menu += "7. trigger列表\n"
    menu += "\n示例：\n"
    menu += "api添加 weather https://api.example.com/weather GET {\"Content-Type\": \"application/json\"} {\"city\": \"北京\"} {} data.temperature \"当前温度：{temperature}℃\"\n"
    menu += "trigger添加 weather message {\"keywords\": [\"天气\", \"温度\"]}\n"
    menu += "trigger添加 weather cron {\"second\": \"0\", \"minute\": \"0\", \"hour\": \"8\"}"
    await send_combined_message(bot, event, menu)

@api_add.handle()
async def handle_api_add(event: MessageEvent, bot: Bot, args: MessageEvent = CommandArg()):
    """处理添加 API 命令"""
    arg_text = args.extract_plain_text().strip()
    if not arg_text:
        await send_combined_message(bot, event, "参数不足，请按照格式输入: api添加 <名称> <URL> <方法> <请求头> <请求参数> <请求体> <解析规则> <响应格式>")
        return
    
    # 解析参数
    parts = arg_text.split()
    if len(parts) < 8:
        await send_combined_message(bot, event, "参数不足，请按照格式输入: api添加 <名称> <URL> <方法> <请求头> <请求参数> <请求体> <解析规则> <响应格式>")
        return
    
    name = parts[0]
    url = parts[1]
    method = parts[2]
    headers = parts[3]
    params = parts[4]
    data = parts[5]
    parse_rule = parts[6]
    response_format = " ".join(parts[7:])
    
    # 保存到配置
    api_config = {
        "url": url,
        "method": method,
        "headers": json.loads(headers) if headers != "{}" else {},
        "params": json.loads(params) if params != "{}" else {},
        "data": json.loads(data) if data != "{}" else {},
        "parse_rule": parse_rule,
        "response_format": response_format
    }
    
    config_manager.add_api(name, api_config)
    await send_combined_message(bot, event, f"API {name} 添加成功")

@api_edit.handle()
async def handle_api_edit(event: MessageEvent, bot: Bot, args: MessageEvent = CommandArg()):
    """处理编辑 API 命令"""
    arg_text = args.extract_plain_text().strip()
    if not arg_text:
        await send_combined_message(bot, event, "参数不足，请按照格式输入: api编辑 <名称> <键> <值>")
        return
    
    # 解析参数
    parts = arg_text.split()
    if len(parts) < 3:
        await send_combined_message(bot, event, "参数不足，请按照格式输入: api编辑 <名称> <键> <值>")
        return
    
    name = parts[0]
    key = parts[1]
    value = " ".join(parts[2:])
    
    # 尝试解析 JSON
    try:
        if key in ["headers", "params", "data"]:
            value = json.loads(value)
    except json.JSONDecodeError:
        pass
    
    # 更新配置
    if config_manager.edit_api(name, key, value):
        await send_combined_message(bot, event, f"API {name} 更新成功")
    else:
        await send_combined_message(bot, event, f"API {name} 不存在")

@api_delete.handle()
async def handle_api_delete(event: MessageEvent, bot: Bot, args: MessageEvent = CommandArg()):
    """处理删除 API 命令"""
    arg_text = args.extract_plain_text().strip()
    if not arg_text:
        await send_combined_message(bot, event, "参数不足，请按照格式输入: api删除 <名称>")
        return
    
    name = arg_text.strip()
    if config_manager.delete_api(name):
        await send_combined_message(bot, event, f"API {name} 删除成功")
    else:
        await send_combined_message(bot, event, f"API {name} 不存在")

@api_list.handle()
async def handle_api_list(event: MessageEvent, bot: Bot):
    """处理 API 列表命令"""
    apis = config_manager.list_apis()
    if not apis:
        await send_combined_message(bot, event, "暂无 API 配置")
        return
    
    msg = "API 列表:\n"
    for name, config in apis.items():
        msg += f"\n{name}:\n"
        msg += f"  URL: {config['url']}\n"
        msg += f"  方法: {config['method']}\n"
        msg += f"  请求头: {config['headers']}\n"
        msg += f"  请求参数: {config['params']}\n"
        msg += f"  请求体: {config['data']}\n"
        msg += f"  解析规则: {config['parse_rule']}\n"
        msg += f"  响应格式: {config['response_format']}\n"
    
    await send_combined_message(bot, event, msg)

@trigger_add.handle()
async def handle_trigger_add(event: MessageEvent, bot: Bot, args: MessageEvent = CommandArg()):
    """处理添加触发方式命令"""
    arg_text = args.extract_plain_text().strip()
    if not arg_text:
        await send_combined_message(bot, event, "参数不足，请按照格式输入: trigger添加 <API名称> <触发类型> <触发配置>")
        return
    
    # 解析参数
    parts = arg_text.split()
    if len(parts) < 3:
        await send_combined_message(bot, event, "参数不足，请按照格式输入: trigger添加 <API名称> <触发类型> <触发配置>")
        return
    
    api_name = parts[0]
    trigger_type = parts[1]
    trigger_config_str = " ".join(parts[2:])
    
    # 验证 API 是否存在
    if not config_manager.get_api(api_name):
        await send_combined_message(bot, event, f"API {api_name} 不存在")
        return
    
    # 解析配置
    try:
        trigger_config_data = json.loads(trigger_config_str) if trigger_config_str != "{}" else {}
    except json.JSONDecodeError:
        await send_combined_message(bot, event, "触发配置格式错误，请输入有效的 JSON 字符串")
        return
    
    # 保存到配置
    trigger_config = {
        "api_name": api_name,
        "trigger_type": trigger_type,
        "trigger_config": trigger_config_data
    }
    
    index = config_manager.add_trigger(trigger_config)
    
    # 如果是定时触发，添加到调度器
    if trigger_type == "cron":
        try:
            cron_config = trigger_config_data
            scheduler.add_job(
                func=lambda: trigger_api(api_name),
                trigger="cron",
                id=f"trigger_{index}",
                **cron_config
            )
        except Exception as e:
            logger.error(f"添加定时任务失败: {e}")
            await send_combined_message(bot, event, "添加定时触发失败，请检查配置格式")
            return
    
    await send_combined_message(bot, event, "触发方式添加成功")

@trigger_delete.handle()
async def handle_trigger_delete(event: MessageEvent, bot: Bot, args: MessageEvent = CommandArg()):
    """处理删除触发方式命令"""
    arg_text = args.extract_plain_text().strip()
    if not arg_text:
        await send_combined_message(bot, event, "参数不足，请按照格式输入: trigger删除 <索引>")
        return
    
    try:
        index = int(arg_text.strip())
        # 移除调度器任务
        trigger = config_manager.get_trigger(index)
        if trigger and trigger["trigger_type"] == "cron":
            try:
                scheduler.remove_job(f"trigger_{index}")
            except Exception as e:
                logger.error(f"移除定时任务失败: {e}")
        
        # 删除配置
        if config_manager.delete_trigger(index):
            await send_combined_message(bot, event, "触发方式删除成功")
        else:
            await send_combined_message(bot, event, "索引超出范围")
    except ValueError:
        await send_combined_message(bot, event, "请输入有效的索引")

@trigger_list.handle()
async def handle_trigger_list(event: MessageEvent, bot: Bot):
    """处理触发方式列表命令"""
    triggers = config_manager.list_triggers()
    if not triggers:
        await send_combined_message(bot, event, "暂无触发方式配置")
        return
    
    msg = "触发方式列表:\n"
    for i, trigger in enumerate(triggers):
        msg += f"\n{i}. API: {trigger['api_name']}\n"
        msg += f"  类型: {trigger['trigger_type']}\n"
        msg += f"  配置: {trigger['trigger_config']}\n"
    
    await send_combined_message(bot, event, msg)

async def trigger_api(api_name: str):
    """触发 API 并发送结果"""
    # 获取 API 配置
    api_config = config_manager.get_api(api_name)
    if not api_config:
        logger.error(f"API {api_name} 不存在")
        return
    
    try:
        # 获取数据
        data = await DataSource.fetch_api_data(
            url=api_config["url"],
            method=api_config["method"],
            headers=api_config["headers"],
            params=api_config["params"],
            data=api_config["data"]
        )
        
        if data:
            # 解析数据
            parsed_data = DataSource.parse_response(data, api_config["parse_rule"])
            
            # 格式化数据
            formatted_data = DataSource.format_response(parsed_data, api_config["response_format"])
            
            # 这里需要根据实际情况确定发送目标
            # 暂时打印到日志
            logger.info(f"API {api_name} 触发结果: {formatted_data}")
            
            # 示例：发送到指定群
            # 注意：需要获取 bot 实例
            # await send_combined_message(bot, event, formatted_data)
            
    except Exception as e:
        logger.error(f"API 触发失败: {e}")

# 消息触发规则
async def message_trigger_rule(event: GroupMessageEvent) -> bool:
    """消息触发规则"""
    triggers = config_manager.list_triggers()
    for trigger in triggers:
        if trigger["trigger_type"] == "message":
            trigger_config_data = trigger["trigger_config"]
            if "keywords" in trigger_config_data:
                for keyword in trigger_config_data["keywords"]:
                    if keyword in event.get_plaintext():
                        return True
    return False

# 消息触发处理器
message_trigger = on_message(rule=message_trigger_rule, priority=10, block=False)

@message_trigger.handle()
async def handle_message_trigger(event: GroupMessageEvent, bot: Bot):
    """处理消息触发"""
    triggers = config_manager.list_triggers()
    for trigger in triggers:
        if trigger["trigger_type"] == "message":
            trigger_config_data = trigger["trigger_config"]
            if "keywords" in trigger_config_data:
                for keyword in trigger_config_data["keywords"]:
                    if keyword in event.get_plaintext():
                        # 获取 API 配置
                        api_name = trigger["api_name"]
                        api_config = config_manager.get_api(api_name)
                        if api_config:
                            try:
                                # 获取数据
                                data = await DataSource.fetch_api_data(
                                    url=api_config["url"],
                                    method=api_config["method"],
                                    headers=api_config["headers"],
                                    params=api_config["params"],
                                    data=api_config["data"]
                                )
                                
                                if data:
                                    # 解析数据
                                    parsed_data = DataSource.parse_response(data, api_config["parse_rule"])
                                    
                                    # 格式化数据
                                    formatted_data = DataSource.format_response(parsed_data, api_config["response_format"])
                                    
                                    # 发送消息
                                    await send_combined_message(bot, event, formatted_data)
                            except Exception as e:
                                logger.error(f"消息触发 API 失败: {e}")
                        break
