import os
import json
import urllib.parse
import requests
from datetime import datetime, timedelta
from zoneinfo import ZoneInfo

TZ = ZoneInfo("Asia/Shanghai")
REPO = os.environ.get("GITHUB_REPOSITORY", "owner/repo")
OWNER, REPO_NAME = REPO.split("/")
BRANCH = os.environ.get("GITHUB_REF_NAME", "main")
BARK_KEY = os.environ.get("BARK_KEY", "").strip()
BARK_SERVER = os.environ.get("BARK_SERVER", "https://api.day.app").strip().rstrip("/")
PAGES_BASE = f"https://{OWNER.lower()}.github.io/{REPO_NAME}"

STATE_PATH = "data/state.json"
TASKS_PATH = "data/tasks.json"
SITE_DIR = "site"

DEFAULT_TASKS = {
    "days": {
        "1": [
            {"slug": "workout", "title": "运动（力量/有氧）", "start": "07:00", "end": "07:40", "category": "健康", "type": "fixed", "priority": 1},
            {"slug": "breakfast", "title": "早餐", "start": "07:40", "end": "08:10", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "commute-study", "title": "通勤听书/英语（弹性）", "start": "09:00", "end": "09:40", "category": "学习", "type": "flex", "priority": 3},
            {"slug": "lunch-walk", "title": "午餐+步行8000步", "start": "12:10", "end": "13:00", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "english-ai", "title": "英语15分钟", "start": "13:00", "end": "13:15", "category": "学习", "type": "fixed", "priority": 2},
            {"slug": "nap", "title": "午休", "start": "13:15", "end": "13:40", "category": "健康", "type": "fixed", "priority": 3},
            {"slug": "dinner", "title": "晚餐/轻食", "start": "18:00", "end": "18:30", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "commute-call", "title": "通勤电话/家庭事务（弹性）", "start": "18:30", "end": "19:00", "category": "家庭", "type": "flex", "priority": 3},
            {"slug": "kid-time", "title": "高质量陪伴孩子", "start": "20:00", "end": "20:30", "category": "家庭", "type": "fixed", "priority": 1},
            {"slug": "side-project", "title": "副业MVP 30分钟", "start": "20:30", "end": "21:00", "category": "副业", "type": "flex", "priority": 1},
            {"slug": "reading", "title": "阅读20分钟", "start": "21:00", "end": "21:20", "category": "意义感/爱好", "type": "fixed", "priority": 1},
            {"slug": "review", "title": "每日复盘10分钟", "start": "21:20", "end": "21:30", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "sleep", "title": "睡觉（目标22:30）", "start": "22:30", "end": "", "category": "健康", "type": "fixed", "priority": 1}
        ],
        "2": [
            {"slug": "workout", "title": "运动（力量/有氧）", "start": "07:00", "end": "07:40", "category": "健康", "type": "fixed", "priority": 1},
            {"slug": "breakfast", "title": "早餐", "start": "07:40", "end": "08:10", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "commute-study", "title": "通勤听书/英语（弹性）", "start": "09:00", "end": "09:40", "category": "学习", "type": "flex", "priority": 3},
            {"slug": "lunch-walk", "title": "午餐+步行8000步", "start": "12:10", "end": "13:00", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "english-ai", "title": "AI场景学习15分钟", "start": "13:00", "end": "13:15", "category": "学习", "type": "fixed", "priority": 2},
            {"slug": "nap", "title": "午休", "start": "13:15", "end": "13:40", "category": "健康", "type": "fixed", "priority": 3},
            {"slug": "dinner", "title": "晚餐/轻食", "start": "18:00", "end": "18:30", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "commute-call", "title": "通勤电话/家庭事务（弹性）", "start": "18:30", "end": "19:00", "category": "家庭", "type": "flex", "priority": 3},
            {"slug": "kid-time", "title": "高质量陪伴孩子", "start": "20:00", "end": "20:30", "category": "家庭", "type": "fixed", "priority": 1},
            {"slug": "family-admin", "title": "家庭事务/体检预约", "start": "20:30", "end": "21:00", "category": "家庭", "type": "flex", "priority": 2},
            {"slug": "reading", "title": "阅读20分钟", "start": "21:00", "end": "21:20", "category": "意义感/爱好", "type": "fixed", "priority": 1},
            {"slug": "review", "title": "每日复盘10分钟", "start": "21:20", "end": "21:30", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "sleep", "title": "睡觉（目标22:30）", "start": "22:30", "end": "", "category": "健康", "type": "fixed", "priority": 1}
        ],
        "3": [
            {"slug": "workout", "title": "运动（力量/有氧）", "start": "07:00", "end": "07:40", "category": "健康", "type": "fixed", "priority": 1},
            {"slug": "breakfast", "title": "早餐", "start": "07:40", "end": "08:10", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "commute-study", "title": "通勤听书/英语（弹性）", "start": "09:00", "end": "09:40", "category": "学习", "type": "flex", "priority": 3},
            {"slug": "lunch-walk", "title": "午餐+步行8000步", "start": "12:10", "end": "13:00", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "english-ai", "title": "英语15分钟", "start": "13:00", "end": "13:15", "category": "学习", "type": "fixed", "priority": 2},
            {"slug": "nap", "title": "午休", "start": "13:15", "end": "13:40", "category": "健康", "type": "fixed", "priority": 3},
            {"slug": "dinner", "title": "晚餐/轻食", "start": "18:00", "end": "18:30", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "commute-call", "title": "通勤电话/家庭事务（弹性）", "start": "18:30", "end": "19:00", "category": "家庭", "type": "flex", "priority": 3},
            {"slug": "kid-time", "title": "高质量陪伴孩子", "start": "20:00", "end": "20:30", "category": "家庭", "type": "fixed", "priority": 1},
            {"slug": "couple-talk", "title": "夫妻交流30分钟", "start": "20:30", "end": "21:00", "category": "家庭", "type": "fixed", "priority": 1},
            {"slug": "reading", "title": "阅读20分钟", "start": "21:00", "end": "21:20", "category": "意义感/爱好", "type": "fixed", "priority": 1},
            {"slug": "review", "title": "每日复盘10分钟", "start": "21:20", "end": "21:30", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "sleep", "title": "睡觉（目标22:30）", "start": "22:30", "end": "", "category": "健康", "type": "fixed", "priority": 1}
        ],
        "4": [
            {"slug": "workout", "title": "运动（力量/有氧）", "start": "07:00", "end": "07:40", "category": "健康", "type": "fixed", "priority": 1},
            {"slug": "breakfast", "title": "早餐", "start": "07:40", "end": "08:10", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "commute-study", "title": "通勤听书/英语（弹性）", "start": "09:00", "end": "09:40", "category": "学习", "type": "flex", "priority": 3},
            {"slug": "lunch-walk", "title": "午餐+步行8000步", "start": "12:10", "end": "13:00", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "english-ai", "title": "AI场景学习15分钟", "start": "13:00", "end": "13:15", "category": "学习", "type": "fixed", "priority": 2},
            {"slug": "nap", "title": "午休", "start": "13:15", "end": "13:40", "category": "健康", "type": "fixed", "priority": 3},
            {"slug": "dinner", "title": "晚餐/轻食", "start": "18:00", "end": "18:30", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "commute-call", "title": "通勤电话/家庭事务（弹性）", "start": "18:30", "end": "19:00", "category": "家庭", "type": "flex", "priority": 3},
            {"slug": "kid-time", "title": "高质量陪伴孩子", "start": "20:00", "end": "20:30", "category": "家庭", "type": "fixed", "priority": 1},
            {"slug": "side-project", "title": "副业MVP 30分钟", "start": "20:30", "end": "21:00", "category": "副业", "type": "flex", "priority": 1},
            {"slug": "reading", "title": "阅读20分钟", "start": "21:00", "end": "21:20", "category": "意义感/爱好", "type": "fixed", "priority": 1},
            {"slug": "review", "title": "每日复盘10分钟", "start": "21:20", "end": "21:30", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "sleep", "title": "睡觉（目标22:30）", "start": "22:30", "end": "", "category": "健康", "type": "fixed", "priority": 1}
        ],
        "5": [
            {"slug": "workout", "title": "运动（力量/有氧）", "start": "07:00", "end": "07:40", "category": "健康", "type": "fixed", "priority": 1},
            {"slug": "breakfast", "title": "早餐", "start": "07:40", "end": "08:10", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "commute-study", "title": "通勤听书/英语（弹性）", "start": "09:00", "end": "09:40", "category": "学习", "type": "flex", "priority": 3},
            {"slug": "lunch-walk", "title": "午餐+步行8000步", "start": "12:10", "end": "13:00", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "english-ai", "title": "英语15分钟", "start": "13:00", "end": "13:15", "category": "学习", "type": "fixed", "priority": 2},
            {"slug": "nap", "title": "午休", "start": "13:15", "end": "13:40", "category": "健康", "type": "fixed", "priority": 3},
            {"slug": "dinner", "title": "晚餐/轻食", "start": "18:00", "end": "18:30", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "commute-call", "title": "通勤电话/家庭事务（弹性）", "start": "18:30", "end": "19:00", "category": "家庭", "type": "flex", "priority": 3},
            {"slug": "kid-time", "title": "高质量陪伴孩子", "start": "20:00", "end": "20:30", "category": "家庭", "type": "fixed", "priority": 1},
            {"slug": "relax", "title": "家庭松弛/电影", "start": "20:30", "end": "21:00", "category": "家庭", "type": "flex", "priority": 3},
            {"slug": "reading", "title": "阅读20分钟", "start": "21:00", "end": "21:20", "category": "意义感/爱好", "type": "fixed", "priority": 1},
            {"slug": "review", "title": "每日复盘10分钟", "start": "21:20", "end": "21:30", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "sleep", "title": "睡觉（目标22:30）", "start": "22:30", "end": "", "category": "健康", "type": "fixed", "priority": 1}
        ],
        "6": [
            {"slug": "workout", "title": "运动（慢跑/羽毛球）", "start": "08:00", "end": "09:00", "category": "健康", "type": "fixed", "priority": 1},
            {"slug": "shopping", "title": "家庭采购", "start": "10:30", "end": "11:30", "category": "家庭", "type": "flex", "priority": 2},
            {"slug": "hobby", "title": "主爱好/朋友小聚/夫妻约会", "start": "14:00", "end": "16:00", "category": "意义感/爱好", "type": "flex", "priority": 2},
            {"slug": "kid", "title": "亲子时间", "start": "16:00", "end": "17:00", "category": "家庭", "type": "fixed", "priority": 1},
            {"slug": "dinner", "title": "晚餐/轻食", "start": "18:00", "end": "18:30", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "family-relax", "title": "家庭松弛/亲子", "start": "20:00", "end": "20:30", "category": "家庭", "type": "flex", "priority": 3},
            {"slug": "reading", "title": "阅读20分钟", "start": "21:00", "end": "21:20", "category": "意义感/爱好", "type": "fixed", "priority": 1},
            {"slug": "review", "title": "每日复盘10分钟", "start": "21:20", "end": "21:30", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "sleep", "title": "睡觉（目标22:30）", "start": "22:30", "end": "", "category": "健康", "type": "fixed", "priority": 1}
        ],
        "7": [
            {"slug": "yoga", "title": "运动（瑜伽/拉伸）", "start": "08:00", "end": "09:00", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "kid-outdoor", "title": "亲子户外", "start": "10:30", "end": "11:30", "category": "家庭", "type": "fixed", "priority": 1},
            {"slug": "family-meeting", "title": "家庭会议30分钟", "start": "11:30", "end": "12:00", "category": "家庭", "type": "fixed", "priority": 1},
            {"slug": "finance-review", "title": "财务复盘30分钟", "start": "14:00", "end": "14:30", "category": "财务", "type": "fixed", "priority": 1},
            {"slug": "hobby-explore", "title": "季度爱好探索/读书输出", "start": "15:30", "end": "16:30", "category": "意义感/爱好", "type": "flex", "priority": 2},
            {"slug": "dinner", "title": "晚餐/轻食", "start": "18:00", "end": "18:30", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "couple-talk", "title": "夫妻无孩对话60分钟", "start": "20:00", "end": "21:00", "category": "家庭", "type": "fixed", "priority": 1},
            {"slug": "reading", "title": "阅读20分钟", "start": "21:00", "end": "21:20", "category": "意义感/爱好", "type": "fixed", "priority": 1},
            {"slug": "review", "title": "每日复盘10分钟", "start": "21:20", "end": "21:30", "category": "健康", "type": "fixed", "priority": 2},
            {"slug": "sleep", "title": "睡觉（目标22:30）", "start": "22:30", "end": "", "category": "健康", "type": "fixed", "priority": 1}
        ]
    }
}


def load_json(path, default):
    try:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def save_json(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_templates():
    t = load_json(TASKS_PATH, None)
    if not t or "days" not in t:
        t = DEFAULT_TASKS
    return t


def date_key(d):
    return d.strftime("%Y-%m-%d")


def build_tasks(date, state, templates):
    key = date_key(date)
    wd = str(date.isoweekday())
    base = templates["days"].get(wd, [])
    tasks = []
    done_ids = set(state.get("done", {}).get(key, []))

    for item in base:
        tid = f"{key}-{item['slug']}"
        tasks.append({
            "id": tid,
            "date": key,
            "title": item["title"],
            "start": item.get("start", ""),
            "end": item.get("end", ""),
            "duration": item.get("duration", 30),
            "category": item.get("category", ""),
            "type": item.get("type", "fixed"),
            "priority": item.get("priority", 2),
            "done": tid in done_ids,
            "carryover": False
        })

    for c in state.get("carryover", []):
        if c.get("from") == key:
            continue
        if c["id"] in done_ids:
            continue
        try:
            from_d = datetime.strptime(c.get("from", key), "%Y-%m-%d").date()
            if (date - from_d).days > 3:
                continue
        except Exception:
            pass
        tasks.append({
            "id": c["id"],
            "date": key,
            "title": c["title"],
            "start": c.get("start", ""),
            "end": c.get("end", ""),
            "duration": c.get("duration", 30),
            "category": c.get("category", ""),
            "type": c.get("type", "flex"),
            "priority": c.get("priority", 2),
            "done": c["id"] in done_ids,
            "carryover": True
        })

    tasks.sort(key=lambda x: (x["start"] or "99:99", x["priority"]))
    return tasks


def clean_carryover(state):
    done_all = set()
    for v in state.get("done", {}).values():
        done_all.update(v)
    new = []
    today = datetime.now(TZ).date()
    for c in state.get("carryover", []):
        if c["id"] in done_all:
            continue
        try:
            from_d = datetime.strptime(c.get("from", date_key(today)), "%Y-%m-%d").date()
            if (today - from_d).days > 3:
                continue
        except Exception:
            pass
        new.append(c)
    state["carryover"] = new


def bark_push(title, body, url=""):
    if not BARK_KEY:
        print("BARK_KEY not set, skip push")
        return False
    t = urllib.parse.quote(title, safe="")
    b = urllib.parse.quote(body, safe="")
    u = f"{BARK_SERVER}/{BARK_KEY}/{t}/{b}"
    params = []
    if url:
        params.append("url=" + urllib.parse.quote(url, safe=""))
    params.append("group=" + urllib.parse.quote("每日计划", safe=""))
    if params:
        u += "?" + "&".join(params)
    try:
        r = requests.get(u, timeout=15)
        print("bark", r.status_code, r.text[:200])
        return r.status_code == 200
    except Exception as e:
        print("bark error", e)
        return False


def check_reminders(state, today_tasks):
    now = datetime.now(TZ)
    key = date_key(now.date())
    reminded = set(state.get("reminded", {}).get(key, []))
    changed = False

    for t in today_tasks:
        if t["done"] or not t.get("start"):
            continue
        if t["id"] in reminded:
            continue
        try:
            hh, mm = map(int, t["start"].split(":"))
            start_dt = now.replace(hour=hh, minute=mm, second=0, microsecond=0)
        except Exception:
            continue
        diff = (start_dt - now).total_seconds() / 60
        if -1 <= diff <= 15:
            url = f"{PAGES_BASE}/daily-{key}.html"
            body = f"{t['start']}{'-' + t['end'] if t.get('end') else ''} · {t['category']}"
            bark_push(f"15分钟后：{t['title']}", body, url)
            reminded.add(t["id"])
            changed = True

    if changed:
        state.setdefault("reminded", {})[key] = sorted(reminded)
    return changed


HTML_TEMPLATE = """<!doctype html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>每日计划</title>
<style>
*{box-sizing:border-box}
body{margin:0;background:#f5f7fb;color:#1f2937;font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;line-height:1.5}
#app{max-width:720px;margin:0 auto;padding:14px}
h1{font-size:19px;margin:0 0 10px}
.tabs{display:flex;gap:8px;margin-bottom:10px}
.tabs button{flex:1;border:1px solid #e5e7eb;background:#fff;border-radius:8px;padding:8px;font-size:14px}
.task{display:flex;gap:8px;align-items:flex-start;background:#fff;border:1px solid #e5e7eb;border-left:4px solid #2563eb;border-radius:10px;padding:10px;margin-bottom:8px}
.task.done{opacity:.55;border-left-color:#16a34a}
.task input{margin-top:4px;transform:scale(1.15)}
.tm{min-width:86px;font-weight:600;font-size:13px}
.bd{flex:1;min-width:0}
.tt{font-weight:600;font-size:15px}
.mm{font-size:12px;color:#6b7280}
.task button{border:1px solid #e5e7eb;background:#fff;border-radius:6px;padding:4px 6px;font-size:12px}
.bar{display:flex;gap:8px;margin-top:14px}
.bar button{flex:1;border:1px solid #2563eb;background:#2563eb;color:#fff;border-radius:8px;padding:9px;font-size:14px}
.bar button:last-child{background:#fff;color:#2563eb}
</style>
</head>
<body>
<div id="app">加载中...</div>
<script>
let DATA = null;
let STATE = null;
const CONFIG = {owner:'',repo:'',branch:'main',pagesBase:''};

async function load() {
  const res = await fetch('data.json?t=' + Date.now());
  DATA = await res.json();
  STATE = DATA.state || {};
  STATE.done = STATE.done || {};
  STATE.carryover = STATE.carryover || [];
  Object.assign(CONFIG, DATA.config || {});
  render();
}

function taskDone(date, id) {
  return (STATE.done[date] || []).includes(id);
}

function setDone(date, id, done) {
  STATE.done[date] = STATE.done[date] || [];
  if (done) {
    if (!STATE.done[date].includes(id)) STATE.done[date].push(id);
  } else {
    STATE.done[date] = STATE.done[date].filter(x => x !== id);
  }
}

function deferTask(date, id) {
  const list = DATA.tasks[date] || [];
  const t = list.find(x => x.id === id);
  if (!t) return;
  STATE.carryover = STATE.carryover || [];
  const newId = 'carry-' + id;
  if (!STATE.carryover.find(x => x.id === newId)) {
    STATE.carryover.push({
      id: newId,
      title: t.title,
      duration: t.duration,
      category: t.category,
      type: 'flex',
      priority: t.priority,
      from: date,
      start: '',
      end: ''
    });
  }
  DATA.tasks[date] = list.filter(x => x.id !== id);
  render();
}

function render() {
  const today = DATA.today;
  const tomorrow = DATA.tomorrow;
  let html = '<h1>每日计划</h1>';
  html += `<div class="tabs"><button onclick="show('${today}')">今天 ${today}</button><button onclick="show('${tomorrow}')">明天 ${tomorrow}</button></div>`;
  html += '<div id="list"></div>';
  html += '<div class="bar"><button onclick="saveState()">保存到云端</button><button onclick="setPat()">设置PAT</button></div>';
  document.getElementById('app').innerHTML = html;
  show(today);
}

function show(date) {
  const tasks = DATA.tasks[date] || [];
  const list = document.getElementById('list');
  list.innerHTML = tasks.map(t => `
    <div class="task ${taskDone(date, t.id) ? 'done' : ''}">
      <input type="checkbox" ${taskDone(date, t.id) ? 'checked' : ''} onchange="toggle('${date}','${t.id}',this.checked)">
      <div class="tm">${t.start || '待排'}${t.end ? '-' + t.end : ''}</div>
      <div class="bd">
        <div class="tt">${t.title}</div>
        <div class="mm">${t.category} · ${t.type === 'fixed' ? '固定' : '弹性'} · 优先级${t.priority}${t.carryover ? ' · 顺延' : ''}</div>
      </div>
      ${t.type === 'flex' ? `<button onclick="deferTask('${date}','${t.id}')">顺延</button>` : ''}
    </div>`).join('');
}

function toggle(date, id, checked) {
  setDone(date, id, checked);
  show(date);
}

function setPat() {
  const p = prompt('输入 GitHub Fine-grained PAT（只授权本仓库 Contents 读写）');
  if (p) localStorage.setItem('gh_pat', p.trim());
}

async function saveState() {
  const pat = localStorage.getItem('gh_pat');
  if (!pat) { alert('请先点“设置PAT”'); return; }
  const api = `https://api.github.com/repos/${CONFIG.owner}/${CONFIG.repo}/contents/data/state.json`;
  const headers = {Authorization: `Bearer ${pat}`, 'Accept': 'application/vnd.github+json'};
  const get = await fetch(api + `?ref=${CONFIG.branch}`, {headers});
  if (!get.ok) { alert('读取 state 失败：' + get.status); return; }
  const meta = await get.json();
  const remote = JSON.parse(decodeURIComponent(escape(atob(meta.content.replace(/\\n/g, '')))));
  remote.done = STATE.done;
  remote.carryover = STATE.carryover;
  const content = btoa(unescape(encodeURIComponent(JSON.stringify(remote, null, 2))));
  const put = await fetch(api, {
    method: 'PUT',
    headers: {...headers, 'Content-Type': 'application/json'},
    body: JSON.stringify({message: 'update state from web', content, sha: meta.sha, branch: CONFIG.branch})
  });
  if (put.ok) alert('已保存，Actions 下次运行会同步'); else alert('保存失败：' + put.status);
}

load();
</script>
</body>
</html>
"""


def main():
    now = datetime.now(TZ)
    today = now.date()
    tomorrow = today + timedelta(days=1)

    state = load_json(STATE_PATH, {
        "done": {},
        "carryover": [],
        "reminded": {},
        "initialized": False
    })
    state.setdefault("done", {})
    state.setdefault("carryover", [])
    state.setdefault("reminded", {})

    templates = get_templates()
    today_tasks = build_tasks(today, state, templates)
    tomorrow_tasks = build_tasks(tomorrow, state, templates)
    clean_carryover(state)

    if not state.get("initialized"):
        bark_push("计划器已启动", "每天任务前15分钟会提醒你", f"{PAGES_BASE}/index.html")
        state["initialized"] = True

    check_reminders(state, today_tasks)

    os.makedirs(SITE_DIR, exist_ok=True)
    data = {
        "today": date_key(today),
        "tomorrow": date_key(tomorrow),
        "tasks": {
            date_key(today): today_tasks,
            date_key(tomorrow): tomorrow_tasks
        },
        "state": state,
        "config": {
            "owner": OWNER,
            "repo": REPO_NAME,
            "branch": BRANCH,
            "pagesBase": PAGES_BASE
        }
    }
    with open(os.path.join(SITE_DIR, "data.json"), "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)

    for name in ["index.html", f"daily-{date_key(today)}.html", f"daily-{date_key(tomorrow)}.html"]:
        with open(os.path.join(SITE_DIR, name), "w", encoding="utf-8") as f:
            f.write(HTML_TEMPLATE)

    save_json(STATE_PATH, state)


if __name__ == "__main__":
    main()
