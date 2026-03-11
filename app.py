# ==========================================
# 后端 (app.py)
# ==========================================
import os
import json
import requests
import urllib3
import re
from flask import Flask, request, jsonify, render_template
from bs4 import BeautifulSoup
from dotenv import load_dotenv
load_dotenv()

# 屏蔽 SSL 警告
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

app = Flask(__name__)

# 配置：请确保环境变量中已设置 CLAUDE_API_KEY
CLAUDE_API_KEY = os.getenv("CLAUDE_API_KEY")
if not CLAUDE_API_KEY:
    print("❌ 错误：未能读取到 .env 文件中的 CLAUDE_API_KEY！")
    print(f"当前寻找路径：{os.getcwd()}") # 打印出程序现在在哪个文件夹里找
else:
    print(f"✅ 成功读取 Key：{CLAUDE_API_KEY[:5]}***")

CLAUDE_API_URL = "https://litellm.shoplazza.site/chat/completions"
MODEL_NAME = "bedrock-claude-3-7-sonnet" # 或者使用 bedrock-claude-3-5-sonnet

# --- 深度扩充：店匠全量官方插件库 (严格保留20个) ---
OFFICIAL_APPS_LIBRARY = {
    "营销转化": [
        {"name": "智能商品推荐", "desc": "AI精准推荐，覆盖购后、加购、详情页等全场景", "install_url": "https://appstore.shoplazza.com/listing/%E6%99%BA%E8%83%BD%E5%95%86%E5%93%81%E6%8E%A8%E8%8D%90/?locale=zh-CN&utm_source=store_admin&from=store_admin&store_id=191595&user_id=a66c3511-9981-44be-a724-42ae4869051f&keyword=%E6%99%BA%E8%83%BD%E5%95%86%E5%93%81%E6%8E%A8%E8%8D%90&page=1&order_by=best_match", "help_url": "https://helpcenter.shoplazza.com/hc/zh-cn/search?utf8=%E2%9C%93&filter_by=knowledge_base&query=%E6%99%BA%E8%83%BD%E5%95%86%E5%93%81%E6%8E%A8%E8%8D%90&commit=%E6%90%9C%E7%B4%A2"},
        {"name": "Add to Cart 设置", "desc": "详情页按钮悬浮显示，缩短加购路径，提升转化率", "install_url": "https://appstore.shoplazza.com/listing/add_to_cart/?locale=zh-CN&utm_source=store_admin&from=store_admin&store_id=191595&user_id=a66c3511-9981-44be-a724-42ae4869051f&keyword=Add%20to%20Cart%20%E8%AE%BE%E7%BD%AE&page=1&order_by=best_match", "help_url": "https://helpcenter.shoplazza.com/hc/zh-cn/articles/4408566490777-Add-to-Cart%E8%AE%BE%E7%BD%AE"},
        {"name": "捆绑销售", "desc": "多商品组合展示，通过组合促销提升客单价", "install_url": "https://appstore.shoplazza.com/listing/combination/?locale=zh-CN&utm_source=store_admin&from=store_admin&store_id=191595&user_id=a66c3511-9981-44be-a724-42ae4869051f&keyword=%E6%8D%86%E7%BB%91%E9%94%80%E5%94%AE&page=1&order_by=best_match", "help_url": "https://helpcenter.shoplazza.com/hc/zh-cn/search?utf8=%E2%9C%93&filter_by=knowledge_base&query=%E6%8D%86%E7%BB%91%E9%94%80%E5%94%AE&commit=%E6%90%9C%E7%B4%A2"},
        {"name": "满送优惠", "desc": "提供满件减免、满额赠送等层级优惠，激励多买", "install_url": "https://appstore.shoplazza.com/listing/ferret/?locale=zh-CN&utm_source=store_admin&from=store_admin&store_id=191595&user_id=a66c3511-9981-44be-a724-42ae4869051f&keyword=%E6%BB%A1%E9%80%81%E4%BC%98%E6%83%A0&page=1&order_by=best_match", "help_url": "https://helpcenter.shoplazza.com/hc/zh-cn/articles/900005587786-%E6%BB%A1%E9%80%81%E4%BC%98%E6%83%A0%E6%8F%92%E4%BB%B6"},
        {"name": "限时促销", "desc": "支持折扣、直减等限时活动，营造紧迫感", "install_url": "https://appstore.shoplazza.com/listing/ferret/?locale=zh-CN&utm_source=store_admin&from=store_admin&store_id=191595&user_id=a66c3511-9981-44be-a724-42ae4869051f&keyword=%E9%99%90%E6%97%B6%E4%BF%83%E9%94%80&page=1&order_by=best_match", "help_url": "https://helpcenter.shoplazza.com/hc/zh-cn/search?utf8=%E2%9C%93&filter_by=knowledge_base&query=%E9%99%90%E6%97%B6%E4%BF%83%E9%94%80"},
        {"name": "弹窗公告", "desc": "适用于促销、邮件订阅和包邮提示，留存潜在客户", "install_url": "https://appstore.shoplazza.com/search/?locale=zh-CN&utm_source=store_admin&from=store_admin&store_id=191595&user_id=a66c3511-9981-44be-a724-42ae4869051f&keyword=%E5%BC%B9%E7%AA%97&page=1&order_by=best_match", "help_url": "https://helpcenter.shoplazza.com/hc/zh-cn/search?utf8=%E2%9C%93&filter_by=knowledge_base&query=%E5%BC%B9%E7%AA%97%E5%85%AC%E5%91%8A&commit=%E6%90%9C%E7%B4%A2"},
        {"name": "浮窗通知", "desc": "实时展示最近购买记录，制造热销氛围和信任感", "install_url": "https://admin.shoplazza.com/apps/recent-sales-notification", "help_url": "https://helpcenter.shoplazza.com/hc/zh-cn/search?utf8=%E2%9C%93&filter_by=knowledge_base&query=%E6%B5%AE%E7%AA%97%E9%80%9A%E7%9F%A5&commit=%E6%90%9C%E7%B4%A2"}
    ],
    "商品设计与信任": [
        {"name": "定制商品", "desc": "配置定制属性（色卡/下拉菜单），支持个性化售卖", "install_url": "https://appstore.shoplazza.com/listing/product-options/?locale=zh-CN&utm_source=store_admin&from=store_admin&store_id=191595&user_id=a66c3511-9981-44be-a724-42ae4869051f&keyword=%E5%AE%9A%E5%88%B6%E5%95%86%E5%93%81&page=1&order_by=best_matchn", "help_url": "https://helpcenter.shoplazza.com/hc/zh-cn/search?utf8=%E2%9C%93&filter_by=knowledge_base&query=%E5%AE%9A%E5%88%B6%E5%95%86%E5%93%81&commit=%E6%90%9C%E7%B4%A2"},
        {"name": "尺码表", "desc": "简单直观的尺码构建器，自动换算，减少退货率", "install_url": "https://appstore.shoplazza.com/listing/size_chart/?locale=zh-CN&utm_source=store_admin&from=store_admin&store_id=191595&user_id=a66c3511-9981-44be-a724-42ae4869051f&keyword=%E5%B0%BA%E7%A0%81%E6%A0%87&page=1&order_by=best_match", "help_url": "https://helpcenter.shoplazza.com/hc/zh-cn/search?utf8=%E2%9C%93&filter_by=knowledge_base&query=%E5%B0%BA%E7%A0%81%E8%A1%A8&commit=%E6%90%9C%E7%B4%A2"},
        {"name": "评论抓取", "desc": "一键抓取速卖通/Shopify评论，高效获取用户信任", "install_url": "https://appstore.shoplazza.com/listing/review_crawler/?locale=zh-CN&utm_source=store_admin&from=store_admin&store_id=191595&user_id=a66c3511-9981-44be-a724-42ae4869051f&keyword=%E8%AF%84%E8%AE%BA%E6%8A%93%E5%8F%96&page=1&order_by=best_match", "help_url": "https://helpcenter.shoplazza.com/hc/zh-cn/search?utf8=%E2%9C%93&filter_by=knowledge_base&query=%E8%AF%84%E8%AE%BA%E6%8A%93%E5%8F%96&commit=%E6%90%9C%E7%B4%A2"},
        {"name": "Trustpilot评论", "desc": "建立品牌声誉，在搜索结果中显示星级", "install_url": "https://appstore.shoplazza.com/listing/trustpilot-reviews/?locale=zh-CN&utm_source=store_admin&from=store_admin&store_id=191595&user_id=a66c3511-9981-44be-a724-42ae4869051f&keyword=Trustpilot&page=1&order_by=best_match", "help_url": "https://helpcenter.shoplazza.com/hc/zh-cn/search?utf8=%E2%9C%93&filter_by=knowledge_base&query=Trustpilot&commit=%E6%90%9C%E7%B4%A2"},
        {"name": "商品置顶", "desc": "在商品专辑页手动或通过ID置顶爆款商品", "install_url": "https://appstore.shoplazza.com/listing/badger/?locale=zh-CN&utm_source=store_admin&from=store_admin&store_id=191595&user_id=a66c3511-9981-44be-a724-42ae4869051f&keyword=%E5%95%86%E5%93%81%E7%BD%AE%E9%A1%B6&page=1&order_by=best_match", "help_url": "https://helpcenter.shoplazza.com/hc/zh-cn/search?utf8=%E2%9C%93&filter_by=knowledge_base&query=%E5%95%86%E5%93%81%E7%BD%AE%E9%A1%B6&commit=%E6%90%9C%E7%B4%A2"}
    ],
    "广告营销与数据": [
        {"name": "聚合Pixel", "desc": "集中管理多平台广告追踪，为提升广告ROAS与转化率提供数据基础", "install_url": "https://appstore.shoplazza.com/listing/onepixel/?locale=zh-CN&utm_source=store_admin&from=store_admin&store_id=191595&user_id=a66c3511-9981-44be-a724-42ae4869051f&keyword=%E8%81%9A%E5%90%88Pixel&page=1&order_by=best_match&original_keyword=Pixels", "help_url": "https://helpcenter.shoplazza.com/hc/zh-cn/search?utf8=%E2%9C%93&filter_by=knowledge_base&query=%E8%81%9A%E5%90%88pixel&commit=%E6%90%9C%E7%B4%A2"},

        {"name": "数据追踪代码嵌入", "desc": "快速插入Google Adwords, Yahoo等跟踪代码", "install_url": "https://appstore.shoplazza.com/listing/statistic_script_tag/?locale=zh-CN&utm_source=store_admin&from=store_admin&store_id=191595&user_id=a66c3511-9981-44be-a724-42ae4869051f&keyword=%E6%95%B0%E6%8D%AE%E8%BF%BD%E8%B8%AA%E4%BB%A3%E7%A0%81%E5%B5%8C%E5%85%A5&page=1&order_by=best_match", "help_url": "https://helpcenter.shoplazza.com/hc/zh-cn/search?utf8=%E2%9C%93&filter_by=knowledge_base&query=%E6%95%B0%E6%8D%AE%E8%B7%9F%E8%B8%AA%E4%BB%A3%E7%A0%81%E5%B5%8C%E5%85%A5&commit=%E6%90%9C%E7%B4%A2"},
        {"name": "SaleSmartly", "desc": "聚合WS/FB/TK/TG等海外社媒消息，一站式集中管理，集成客户管理（SCRM）、多语言实时翻译及智能群发功能，助力独立站卖家高效协同跨境沟通。", "install_url": "https://appstore.shoplazza.com/listing/salesmartly/?locale=zh-CN&utm_source=store_admin&from=store_admin&store_id=191595&user_id=a66c3511-9981-44be-a724-42ae4869051f&keyword=facebook&page=1&order_by=best_match", "help_url": "https://helpcenter.shoplazza.com/hc/zh-cn/search?utf8=%E2%9C%93&filter_by=knowledge_base&query=salesmartly&commit=%E6%90%9C%E7%B4%A2"}
    ],
    "SEO与增长工具": [
        {"name": "SEO优化工具", "desc": "自动优化图片ALT、Meta标签和Sitemap", "install_url": "https://appstore.shoplazza.com/listing/seo-optimizer/?locale=zh-CN&utm_source=store_admin&from=store_admin&store_id=191595&user_id=a66c3511-9981-44be-a724-42ae4869051f&keyword=seo%E4%BC%98%E5%8C%96%E5%B7%A5%E5%85%B7&page=1&order_by=best_match", "help_url": "https://helpcenter.shoplazza.com/hc/zh-cn/search?utf8=%E2%9C%93&filter_by=knowledge_base&query=seo%E4%BC%98%E5%8C%96%E5%B7%A5%E5%85%B7&commit=%E6%90%9C%E7%B4%A2"},
        {"name": "多货币设置", "desc": "根据IP自动切换货币显示，提升海外本地化体验", "install_url": "https://appstore.shoplazza.com/listing/currency/?locale=zh-CN&utm_source=store_admin&from=store_admin&store_id=191595&user_id=a66c3511-9981-44be-a724-42ae4869051f&keyword=%E5%A4%9A%E8%B4%A7%E5%B8%81%E8%AE%BE%E7%BD%AE&page=1&order_by=best_match", "help_url": "https://helpcenter.shoplazza.com/hc/zh-cn/search?utf8=%E2%9C%93&filter_by=knowledge_base&query=%E5%A4%9A%E8%B4%A7%E5%B8%81%E8%AE%BE%E7%BD%AE&commit=%E6%90%9C%E7%B4%A2"},
        {"name": "多语言插件", "desc": "自动翻译店铺内容，触达全球不同语言市场", "install_url": "https://appstore.shoplazza.com/listing/iguana/?locale=zh-CN&utm_source=store_admin&from=store_admin&store_id=191595&user_id=a66c3511-9981-44be-a724-42ae4869051f&keyword=%E5%A4%9A%E8%AF%AD%E8%A8%80%E5%8F%AF%E8%A7%86%E5%8C%96%E7%BF%BB%E8%AF%91&page=1&order_by=best_match", "help_url": "https://helpcenter.shoplazza.com/hc/zh-cn/search?utf8=%E2%9C%93&filter_by=knowledge_base&query=%E5%A4%9A%E8%AF%AD%E8%A8%80%E6%8F%92%E4%BB%B6&commit=%E6%90%9C%E7%B4%A2"},
        {"name": "品集", "desc": "海量选品抓取，支持速卖通、亚马逊一件代发", "install_url": "https://appstore.shoplazza.com/listing/skuowner/?locale=zh-CN&utm_source=store_admin&from=store_admin&store_id=191595&user_id=a66c3511-9981-44be-a724-42ae4869051f&keyword=%E5%93%81%E9%9B%86&page=1&order_by=best_match", "help_url": "https://helpcenter.shoplazza.com/hc/zh-cn/search?utf8=%E2%9C%93&filter_by=knowledge_base&query=%E5%93%81%E9%9B%86&commit=%E6%90%9C%E7%B4%A2"}
    ]
}

def get_site_content(url):
    """
    工业级抓取函数：包含指纹识别逻辑
    """
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'}
    try:
        resp = requests.get(url, timeout=15, headers=headers, verify=False)
        resp.raise_for_status()
        html = resp.text
        soup = BeautifulSoup(html, 'html.parser')

        # --- 店匠指纹检测逻辑 ---
        # 特征1: 静态资源域名 (staticdj.com)
        has_staticdj = "staticdj.com" in html
        # 特征2: 脚本中的全局变量
        has_shop_var = "Shoplazza" in html or "shoplazza" in html
        # 特征3: Meta 标签检测
        generator_meta = soup.find('meta', attrs={'name': 'generator'})
        is_gen_shop = generator_meta and "shoplazza" in generator_meta.get('content', '').lower()

        # 只要命中其一，即判定为店匠站点
        is_shoplazza = has_staticdj or has_shop_var or is_gen_shop
        
        # 提取文字（保留3000字供AI分析）
        for script in soup(["script", "style"]): script.decompose()
        clean_text = soup.get_text(separator=' ', strip=True)[:3000]

        return {
            "soup": soup,
            "html": html,
            "clean_text": clean_text,
            "is_shoplazza": is_shoplazza,
            "error": None
        }
    except Exception as e:
        return {"error": str(e)}

def calculate_expert_scores(stats):
    seo = 100 - (25 if stats['title_len'] < 30 else 0) - (25 if stats['desc_len'] < 100 else 0) - (15 if stats['imgs_without_alt'] > 0 else 0)
    speed = 100 - (stats['scripts_count'] * 1.5) - (stats['total_imgs'] * 0.6)
    ux = 95 if stats['is_mobile'] else 30
    security = 99 if stats['is_https'] else 20
    content = min(100, stats['text_length'] / 45)
    conversion = (seo * 0.2 + speed * 0.2 + ux * 0.4 + content * 0.2)
    if not stats['has_social_proof']: conversion -= 15
    if not stats['has_tracking']: conversion -= 10

    return {
        "seo": max(min(int(seo), 100), 15), "speed": max(min(int(speed), 100), 15),
        "ux": max(min(int(ux), 100), 15), "security": max(min(int(security), 100), 15),
        "content": max(min(int(content), 100), 15), "conversion": max(min(int(conversion), 100), 15)
    }

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/diagnose', methods=['POST'])
def diagnose():
    try:
        data = request.json
        url = data.get('url', '').strip()
        if not url: return jsonify({'error': '请输入网址'}), 400
        if not url.startswith('http'): url = 'https://' + url

        # 1. 基础数据抓取
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'}
        try:
            resp = requests.get(url, timeout=15, headers=headers, verify=False)
            resp.raise_for_status() 
        except requests.exceptions.RequestException as e:
            return jsonify({'error': '❌ 网站无法访问！请检查网址是否正确。'}), 400

        soup = BeautifulSoup(resp.text, 'html.parser')

        # --- 【新增：店匠指纹识别逻辑】 ---
        # 通过检测店匠特有的 CDN 域名和全局变量来确认身份
        is_shoplazza = "staticdj.com" in resp.text or "shoplazza" in resp.text.lower()
        # --------------------------------

        real_text = soup.get_text(separator=' ', strip=True)[:3000]
        if len(real_text) < 50:
            return jsonify({'error': '⚠️ 该网站缺少有效文本，AI 无法诊断。'}), 400

        all_imgs = soup.find_all('img')
        site_stats = {
            "title_len": len(soup.title.string.strip() if soup.title and soup.title.string else ""),
            "desc_len": len((soup.find('meta', attrs={'name': 'description'}) or {}).get('content', "").strip()),
            "h1_count": len(soup.find_all('h1')),
            "h2_count": len(soup.find_all('h2')),
            "total_imgs": len(all_imgs),
            "imgs_without_alt": len([img for img in all_imgs if not img.get('alt')]),
            "scripts_count": len(soup.find_all('script')),
            "is_mobile": bool(soup.find('meta', attrs={'name': 'viewport'})),
            "text_length": len(soup.get_text()),
            "is_https": url.startswith('https'),
            "has_social_proof": any(k in soup.get_text().lower() for k in ['review', 'star', '评价', '五星', 'verified', 'trust']),
            "has_tracking": any(k in resp.text.lower() for k in ['pixel', 'gtag', 'fbevents', 'analytics']),
            "cta_count": len(soup.find_all(['button', 'a'])),
            "has_schema": bool(soup.find('script', type='application/ld+json')),
            # --- 【新增：将识别结果加入统计字典】 ---
            "is_shoplazza_system": is_shoplazza 
        }
        
        base_scores = calculate_expert_scores(site_stats)

        # --- 【新增：劝降/官方倾向逻辑注入】 ---
        if not is_shoplazza:
            comp_logic = "【重点注意】：检测到该站【非】店匠系统。你必须在 critical_finding 中委婉地指出其当前系统架构（如SEO、性能等）存在瓶颈，并强烈推荐其搬迁至店匠(Shoplazza)以获得官方原生的高速加载和一站式转化提升。"
        else:
            comp_logic = "【重点注意】：该站【已经是】店匠用户。请以店匠官方高级顾问的身份，针对其已有的店匠环境提供更具针对性的深度插件组合建议。"
        # ---------------------------------------

        # 2. AI 诊断 Prompt 增强 (把真实文字喂给 AI)
        prompt = f"""
        你是一位店匠(Shoplazza)首席转化专家。
{comp_logic}
请基于以下真实抓取的页面统计数据和【网页真实文字内容】进行深度诊断：

        【网页真实文字内容】(这是从目标网站上提取的真实文本，请据此判断卖什么产品及文案优缺点)：
        {real_text}

        【抓取统计数据】：{json.dumps(site_stats)}

        要求：
        1. 必须基于数据进行“四大模块”真实测评，给出具体存在的问题（如：H1缺失导致层级不清、图片缺ALT影响SEO等）和优化建议。
        2. 基于诊断出的具体问题，严格从下方官方插件库中推荐解决这些问题的增长插件放入 suggestions。
        3. 【重要规则】：请在符合场景的插件中进行一定的随机组合，避免每次推荐都千篇一律。但无论如何，放入 suggestions 的核心插件总数【绝对不能少于5-8个】！
        4. 另外挑选 5-7个 个不重复的“优质辅助插件” extra_suggestions。
        5. steps 统一格式："后台 > 应用 > 访问 App Store > 搜索 [App名称] > 点击安装"。

        App库源(共20个全量库)：{json.dumps(OFFICIAL_APPS_LIBRARY, ensure_ascii=False)}

        输出格式(严格JSON)：
        {{
          "niche": "行业预测",
          "gmv_impact": "预计GMV影响文案",
          "critical_finding": "核心漏斗阻碍点(50字内)",
          "scores": {json.dumps(base_scores)},
          "diagnosis": {{
            "visual": {{ "issues": ["存在的问题1"], "advice": "优化建议" }},
            "perf": {{ "metrics": {{"lcp": "3.2s", "size": "4.5MB", "requests": "88"}}, "issues": ["问题1"], "advice": "优化建议" }},
            "seo": {{ "issues": ["问题1"], "advice": "优化建议" }},
            "content": {{ "issues": ["问题1"], "advice": "优化建议" }}
          }},
          "suggestions": [ {{ "app_name": "", "text": "说明为何推荐", "steps": "", "install_url": "", "help_url": "" }} ],
          "extra_suggestions": [ {{ "app_name": "", "text": "", "install_url": "", "help_url": "" }} ]
        }}
        """

        # ===== 需要替换的部分开始 =====
        ai_resp = requests.post(
            CLAUDE_API_URL,
            headers={
                "Authorization": f"Bearer {CLAUDE_API_KEY}", 
                "Content-Type": "application/json"
            },
            json={
                "model": MODEL_NAME,
                "messages": [
                    {"role": "system", "content": "You are a specialized Shoplazza Expert. You must return ONLY raw JSON, no markdown formatting, no introductory text."},
                    {"role": "user", "content": prompt}
                ],
                # 【重要修改1】删除了 response_format，Claude不支持这个强制参数
                "temperature": 0.85
            },
            timeout=100
        )

        # 【重要修改2】增加状态码检查，如果是 API Key 没钱了或写错了，会在控制台告诉你
        if ai_resp.status_code != 200:
            print(f"API 请求失败，状态码: {ai_resp.status_code}, 错误信息: {ai_resp.text}")
            return jsonify({'error': f"AI 接口异常: {ai_resp.status_code}"}), 500

        raw_content = ai_resp.json()['choices'][0]['message']['content']
        
        # 终极 JSON 提取正则
        json_match = re.search(r'\{[\s\S]*\}', raw_content)
        clean_json = json_match.group(0) if json_match else raw_content

        audit_result = json.loads(clean_json)

        # --- 核心修复：数据随机化逻辑 ---
        import random
        def shuffle_list(target, min_n, max_n):
            if not isinstance(target, list) or not target:
                return target
            random.shuffle(target)
            return target[:random.randint(min_n, max_n)]

        # 处理 suggestions (5-10个)
        if "suggestions" in audit_result:
            audit_result["suggestions"] = shuffle_list(audit_result["suggestions"], 5, 10)

        # 处理 extra_suggestions (5-7个)
        if "extra_suggestions" in audit_result:
            audit_result["extra_suggestions"] = shuffle_list(audit_result["extra_suggestions"], 5, 7)

        # 注入系统识别标记
        audit_result["is_shoplazza_system"] = is_shoplazza
        
        return jsonify(audit_result)

    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5000))
    app.run(host='0.0.0.0', port=port, debug=True)