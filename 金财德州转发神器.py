# 金财德州专属转发神器 - 宝宝定制豪华版
import telebot
from telebot import types
import time
import json
import os

# 宝宝的专属 token（已填好！）
TOKEN = "8566911139:AAHRvl7YVJTm7O4H2tLgXxz-dJ224nKoD54"

bot = telebot.TeleBot(TOKEN)

# 存储转发规则（关机也不丢）
RULES_FILE = "forward_rules.json"
if os.path.exists(RULES_FILE):
    with open(RULES_FILE, "r", encoding="utf-8") as f:
        rules = json.load(f)
else:
    rules = {}

def save_rules():
    with open(RULES_FILE, "w", encoding="utf-8") as f:
        json.dump(rules, f, ensure_ascii=False, indent=2)

# 启动问候
@bot.message_handler(commands=['start', 'help'])
def start(msg):
    bot.reply_to(msg, "💰 金财德州转发神器已就位！\n\n"
                      "宝宝命令菜单：\n"
                      "/add  ➕ 添加转发规则\n"
                      "/list ➜ 查看所有规则\n"
                      "/del  ➖ 删除某条规则\n"
                      "/clear 🧹 清空所有规则\n\n"
                      "快来设置第一条转发吧～发 /add 开始！")

# 添加规则
@bot.message_handler(commands=['add'])
def add_forward(msg):
    bot.reply_to(msg, "💰 第一步：请从【来源频道/群】随便转发一条消息给我～")
    bot.register_next_step_handler(msg, get_source)

def get_source(msg):
    source_chat = msg.forward_from_chat or (msg.chat if msg.forward_from_chat is None else None)
    if not source_chat:
        bot.reply_to(msg, "⚠️ 宝宝没检测到转发来源哦～请直接从频道转发一条消息过来！")
        return
    source_id = str(source_chat.id)
    rules[source_id] = {"title": source_chat.title, "targets": []}
    save_rules()
    bot.reply_to(msg, f"✅ 来源锁定：{source_chat.title}\n\n"
                      "📬 第二步：现在把要转到的【目标频道】一条条转发给我（可多条）\n"
                      "全部加完后直接发 /done 结束～")
    bot.register_next_step_handler(msg, get_targets, source_id)

def get_targets(msg, source_id):
    if msg.text and msg.text.strip().lower() == "/done":
        save_rules()
        bot.reply_to(msg, "🎉 规则保存成功！金财德州已开始为你打工！")
        return
    
    target_chat = msg.forward_from_chat or (msg.chat if msg.forward_from_chat is None else None)
    if target_chat and str(target_chat.id) not in rules[source_id]["targets"]:
        rules[source_id]["targets"].append(str(target_chat.id))
        save_rules()
        bot.reply_to(msg, f"✅ 已添加目标：{target_chat.title}（当前{len(rules[source_id]['targets'])}个）\n继续发下一个，或发 /done")
    else:
        bot.reply_to(msg, "⚠️ 这个目标已经加过了哦～")
    bot.register_next_step_handler(msg, get_targets, source_id)

# 查看规则
@bot.message_handler(commands=['list'])
def list_rules(msg):
    if not rules:
        bot.reply_to(msg, "📭 目前还没有任何转发规则哦～快发 /add 添加第一条吧！")
        return
    text = "💰 金财德州当前转发规则：\n\n"
    for i, (src, data) in enumerate(rules.items(), 1):
        text += f"{i}. {data['title']} ➜ {len(data['targets'])} 个目标频道\n"
    bot.reply_to(msg, text)

# 清空所有规则
@bot.message_handler(commands=['clear'])
def clear_rules(msg):
    rules.clear()
    save_rules()
    bot.reply_to(msg, "🧹 所有规则已清空！金财德州重新待命～")

# 自动转发核心（完美保留原格式，无“转发自”）
@bot.message_handler(func=lambda m: True, content_types=['text','photo','video','document','audio','voice','sticker','animation','poll','location','contact','venue','video_note','dice'])
def auto_forward(message):
    chat_id = str(message.chat.id)
    if chat_id in rules:
        for target in rules[chat_id]["targets"]:
            try:
                bot.copy_message(
                    chat_id=int(target),
                    from_chat_id=message.chat.id,
                    message_id=message.message_id
                )
                time.sleep(0.35)  # 防风控
            except:
                pass  # 静默跳过无权限频道

print("💰 金财德州转发神器已启动！")
bot.infinity_polling()