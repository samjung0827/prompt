# -*- coding: utf-8 -*-
"""'오늘의 프롬프트' 페이지 만들기 (삼정 릴스 자동 DM 이 보내는 링크의 도착지).

  python -X utf8 build.py
      prompts.json 을 읽어 index.html 을 다시 만든다.
  python -X utf8 build.py add <post.json> --at 2026-12-14T18:00:00+09:00 [--url <릴스 주소>]
      그 편의 프롬프트를 prompts.json 에 넣고(같은 id 는 바꿔 넣는다) index.html 을 다시 만든다.
      --at 은 그 편의 발행 시각이다. 그 시각 전에는 페이지에 보이지 않는다.
  python -X utf8 build.py remove <편 id>
      그 편을 prompts.json 에서 빼고 index.html 을 다시 만든다(발행이 보류·취소된 편).
  어느 명령이든 끝에 --push 를 붙이면 공개 저장소(samjung0827/prompt)에 올린다.
  페이지 주소: https://samjung0827.github.io/prompt/

이 폴더의 내용은 누구나 볼 수 있는 곳에 올라간다. 그래서 이메일, 전화번호, 열쇠처럼 보이는
글이 들어 있으면 넣지 않고 멈춘다.
"""
import datetime
import json
import os
import re
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "prompts.json")
OUT = os.path.join(HERE, "index.html")

BAD = [
    ("이메일", re.compile(r"[\w.+-]+@[\w-]+\.[\w.-]+")),
    ("전화번호", re.compile(r"01[016789][-. ]?\d{3,4}[-. ]?\d{4}")),
    ("열쇠처럼 보이는 글", re.compile(r"(sk-[A-Za-z0-9]{16,}|eyJ[A-Za-z0-9_-]{20,}|[A-Za-z0-9_-]{40,})")),
]


def load():
    if not os.path.exists(DATA):
        return []
    with open(DATA, encoding="utf-8") as f:
        return json.load(f)


def save(items):
    items.sort(key=lambda x: x["at"], reverse=True)
    with open(DATA, "w", encoding="utf-8", newline="\n") as f:
        json.dump(items, f, ensure_ascii=False, indent=1)
        f.write("\n")


def tip_of(guide):
    m = re.search(r"💡\s*팁\s*[:：]\s*(.+)", guide or "")
    return m.group(1).strip() if m else ""


def check(item):
    for k in ("title", "prompt", "tip"):
        for name, rx in BAD:
            m = rx.search(item.get(k, ""))
            if m:
                sys.exit("넣지 않았습니다: %s 의 %s 에 %s 이(가) 있습니다." % (item["id"], k, name))


def add(post_path, at, url):
    with open(post_path, encoding="utf-8") as f:
        j = json.load(f)
    dm = j.get("dm") or {}
    prompt = (dm.get("prompt") or "").strip()
    if not prompt:
        sys.exit("넣지 않았습니다: %s 에 dm.prompt 가 없습니다." % post_path)
    try:
        t = datetime.datetime.fromisoformat(at.replace("Z", "+00:00"))
    except ValueError:
        sys.exit("넣지 않았습니다: --at 을 읽지 못했습니다(예: 2026-12-14T18:00:00+09:00).")
    if t.tzinfo is None:
        sys.exit("넣지 않았습니다: --at 에 시간대가 없습니다(끝에 +09:00 을 붙인다).")
    if url and not re.match(r"^https://(www\.)?instagram\.com/[\w/.-]+/?$", url):
        sys.exit("넣지 않았습니다: --url 은 인스타그램 게시물 주소만 됩니다.")
    item = {
        "id": j["id"],
        "at": t.astimezone(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "title": j["title"].strip(),
        "prompt": prompt,
        "tip": tip_of(dm.get("guide")),
        "url": url or "",
    }
    check(item)
    items = [x for x in load() if x["id"] != item["id"]]
    items.append(item)
    save(items)
    return item


PAGE = r"""<!doctype html>
<html lang="ko">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="robots" content="noindex">
<title>오늘의 프롬프트 | 삼정</title>
<meta name="description" content="삼정 릴스에서 약속드린 무료 프롬프트를 날짜별로 모아 둔 곳입니다.">
<meta property="og:title" content="오늘의 프롬프트 | 삼정">
<meta property="og:description" content="영상에 나온 프롬프트를 복사해서 바로 써 보세요.">
<style>
:root{--bg:#f4f5f7;--card:#fff;--ink:#14171f;--sub:#5b6472;--line:#e3e6ec;--accent:#1f5eff;--soft:#eef3ff}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--ink);font-family:Pretendard,-apple-system,BlinkMacSystemFont,"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif;line-height:1.6;-webkit-text-size-adjust:100%}
.wrap{max-width:640px;margin:0 auto;padding:22px 16px 48px}
.brand{font-size:13px;color:var(--sub);font-weight:700}
h1{font-size:26px;margin:2px 0 6px;letter-spacing:-.02em}
header p{margin:0;color:var(--sub);font-size:15px}
.card{background:var(--card);border:1px solid var(--line);border-radius:16px;padding:18px 16px;margin-top:16px}
.badge{display:inline-block;background:var(--soft);color:var(--accent);font-weight:700;font-size:12px;padding:3px 9px;border-radius:999px}
.date{color:var(--sub);font-size:13px;margin-left:6px}
h2{font-size:19px;margin:8px 0 12px;letter-spacing:-.01em;line-height:1.4}
.copy{display:block;width:100%;border:0;border-radius:12px;background:var(--accent);color:#fff;font-size:17px;font-weight:700;padding:14px;cursor:pointer;font-family:inherit}
.copy.done{background:#16a34a}
pre{white-space:pre-wrap;word-break:break-word;background:#f8f9fb;border:1px solid var(--line);border-radius:12px;padding:14px;margin:12px 0 0;font-family:inherit;font-size:14.5px;line-height:1.65}
.how{margin:14px 0 0;padding:0;list-style:none;font-size:14.5px}
.tip{margin-top:10px;font-size:14.5px;background:#fff8e6;border-radius:10px;padding:10px 12px}
.reel{display:inline-block;margin-top:12px;font-size:14px;color:var(--accent);text-decoration:none;font-weight:600}
h3{font-size:16px;margin:28px 0 0;color:var(--sub)}
details{background:var(--card);border:1px solid var(--line);border-radius:14px;margin-top:10px;padding:0 14px}
summary{cursor:pointer;padding:14px 0;font-weight:600;font-size:15px;list-style:none;display:flex;gap:8px;align-items:baseline}
summary::-webkit-details-marker{display:none}
summary .d{color:var(--sub);font-weight:500;font-size:13px;flex:none}
details[open]{padding-bottom:14px}
footer{margin-top:30px;text-align:center;color:var(--sub);font-size:14px}
.cta{display:block;margin:12px auto 0;max-width:320px;text-decoration:none;border-radius:12px;border:1.5px solid var(--ink);color:var(--ink);font-weight:700;padding:12px}
.ig{display:inline-block;margin-top:14px;color:var(--sub);font-size:13px;text-decoration:none}
</style>
</head>
<body>
<div class="wrap">
<header>
<div class="brand">삼정 · 오늘의 AI</div>
<h1>오늘의 프롬프트</h1>
<p>영상에서 약속드린 프롬프트예요. 「프롬프트 복사」를 누르고 챗GPT에 붙여넣으면 됩니다.</p>
</header>
<main id="app"></main>
<footer>
<div>결과를 받아보고 실제 제작이 고민되면 편하게 문의 주세요 🙌</div>
<a class="cta" href="https://samjung.ai.kr" rel="noopener">무료 상담 신청하기</a>
<a class="ig" href="https://www.instagram.com/3jung_web/" rel="noopener">인스타그램 @3jung_web</a>
</footer>
</div>
<script id="data" type="application/json">__DATA__</script>
<script>
(function(){
  var all=JSON.parse(document.getElementById('data').textContent);
  var now=Date.now();
  var items=all.filter(function(x){return Date.parse(x.at)<=now}).sort(function(a,b){return Date.parse(b.at)-Date.parse(a.at)});
  var app=document.getElementById('app');
  function el(tag,cls,text){var e=document.createElement(tag);if(cls)e.className=cls;if(text!=null)e.textContent=text;return e}
  function kst(ms){return new Date(ms+9*3600*1000)}
  function fmt(at){var d=kst(Date.parse(at));return d.getUTCFullYear()+'.'+(d.getUTCMonth()+1)+'.'+d.getUTCDate()}
  function copy(text,btn){
    function ok(){btn.textContent='복사됐어요 ✓ 챗GPT에 붙여넣으세요';btn.classList.add('done');setTimeout(function(){btn.textContent='프롬프트 복사';btn.classList.remove('done')},2600)}
    function old(){
      var ta=document.createElement('textarea');ta.value=text;ta.setAttribute('readonly','');ta.style.position='fixed';ta.style.top='0';ta.style.opacity='0';
      document.body.appendChild(ta);ta.focus();ta.select();ta.setSelectionRange(0,text.length);
      var done=false;try{done=document.execCommand('copy')}catch(e){}
      document.body.removeChild(ta);
      if(done){ok()}else{btn.textContent='아래 글을 길게 눌러 복사해 주세요'}
    }
    if(navigator.clipboard&&window.isSecureContext){navigator.clipboard.writeText(text).then(ok,old)}else{old()}
  }
  function body(x){
    var f=document.createDocumentFragment();
    var b=el('button','copy','프롬프트 복사');b.type='button';b.addEventListener('click',function(){copy(x.prompt,b)});f.appendChild(b);
    f.appendChild(el('pre',null,x.prompt));
    var ul=el('ul','how');
    ['① 위의 「프롬프트 복사」 누르기','② 챗GPT 새 대화에 붙여넣기','③ [대괄호] 안만 내 상황으로 바꿔서 보내기'].forEach(function(t){ul.appendChild(el('li',null,t))});
    f.appendChild(ul);
    if(x.tip){f.appendChild(el('div','tip','💡 팁: '+x.tip))}
    if(x.url){var a=el('a','reel','이 프롬프트가 나온 영상 보기 →');a.href=x.url;a.rel='noopener';f.appendChild(a)}
    return f;
  }
  if(!items.length){app.appendChild(el('div','card','곧 첫 프롬프트가 올라옵니다.'));return}
  var top=items[0],c=el('section','card'),head=el('div');
  var today=fmt(new Date(now).toISOString())===fmt(top.at);
  head.appendChild(el('span','badge',today?'오늘의 프롬프트':'가장 최근 프롬프트'));
  head.appendChild(el('span','date',fmt(top.at)));
  c.appendChild(head);c.appendChild(el('h2',null,top.title));c.appendChild(body(top));app.appendChild(c);
  if(items.length>1){
    app.appendChild(el('h3',null,'지난 프롬프트'));
    items.slice(1).forEach(function(x){
      var d=el('details'),s=el('summary');
      s.appendChild(el('span','d',fmt(x.at)));s.appendChild(el('span',null,x.title));
      d.appendChild(s);d.appendChild(body(x));app.appendChild(d);
    });
  }
})();
</script>
</body>
</html>
"""


def build():
    items = load()
    for x in items:
        check(x)
    data = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(PAGE.replace("__DATA__", data))
    return len(items)


def git(*args, check=True):
    r = subprocess.run(["git", "-C", HERE] + list(args), capture_output=True, text=True, encoding="utf-8", errors="replace")
    if check and r.returncode != 0:
        sys.exit("git %s 실패: %s" % (args[0], (r.stderr or r.stdout).strip()[:300]))
    return r


def sync_down():
    """올리기 전에 공개 저장소의 최신 내용으로 맞춘다. 서로 다르게 고쳐져 있으면 아무것도 바꾸지 않고 멈춘다."""
    git("fetch", "-q", "origin", "main")
    r = git("merge", "-q", "--ff-only", "origin/main", check=False)
    if r.returncode != 0:
        sys.exit("멈췄습니다: 이 폴더와 공개 저장소의 내용이 서로 다르게 고쳐져 있습니다. 아무것도 바꾸지 않았습니다.")


def push(note):
    """바뀐 것을 공개 저장소에 올린다. 작성자 주소가 noreply 가 아니면 멈춘다(개인 이메일이 공개 기록에 남지 않게)."""
    email = git("config", "user.email", check=False).stdout.strip()
    if not email.endswith("@users.noreply.github.com"):
        sys.exit("올리지 않았습니다: 이 폴더의 git 작성자 주소가 noreply 주소가 아닙니다.")
    git("add", "-A")
    if not git("status", "--porcelain").stdout.strip():
        print("올릴 것이 없습니다(공개 저장소와 같습니다).")
        return
    git("commit", "-q", "-m", "Prompt page: %s" % note)
    r = git("push", "-q", "origin", "HEAD:main", check=False)
    if r.returncode != 0:
        sys.exit("올리지 못했습니다(이 컴퓨터에는 저장됨, 다음에 다시 올리면 됩니다): %s" % (r.stderr or r.stdout).strip()[:300])
    print("공개 저장소에 올렸습니다. 1~2분 뒤 페이지에 보입니다: https://samjung0827.github.io/prompt/")


def main(argv):
    do_push = "--push" in argv
    argv = [a for a in argv if a != "--push"]
    if do_push:
        sync_down()
    note = "rebuild"
    if len(argv) >= 2 and argv[0] == "add":
        at = url = None
        rest = argv[2:]
        for i, a in enumerate(rest):
            if a == "--at" and i + 1 < len(rest):
                at = rest[i + 1]
            if a == "--url" and i + 1 < len(rest):
                url = rest[i + 1]
        if not at:
            sys.exit("--at <발행 시각> 이 필요합니다.")
        item = add(argv[1], at, url)
        note = "add %s" % item["id"]
        print("넣었습니다: %s (%s)" % (item["id"], item["at"]))
    elif len(argv) == 2 and argv[0] == "remove":
        items = load()
        kept = [x for x in items if x["id"] != argv[1]]
        if len(kept) == len(items):
            sys.exit("그런 편이 없습니다: %s" % argv[1])
        save(kept)
        note = "remove %s" % argv[1]
        print("뺐습니다: %s" % argv[1])
    elif argv:
        sys.exit(__doc__)
    print("index.html 을 만들었습니다: 프롬프트 %d개" % build())
    if do_push:
        push(note)


if __name__ == "__main__":
    main(sys.argv[1:])
